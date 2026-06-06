import torch as th
from torch import nn
from torch.amp import autocast

from layers import Linear3D, get_non_linear, get_st_embedding
from utils import num_curl_loss


class FeatFusion(nn.Module):
    def __init__(self, args, device) -> None:
        super().__init__()
        self.non_linear = get_non_linear(args)
        self.st_embed = get_st_embedding(args, device)

        # Backward-compatible defaults that match the original implementation.
        self.cont_feat_dim = getattr(args, "cont_feat_dim", 10)
        self.wind_dire_index = getattr(args, "wind_dire_index", 10)
        self.weather_index = getattr(args, "weather_index", 11)
        self.hour_index = getattr(args, "hour_index", 12)
        self.weekday_index = getattr(args, "weekday_index", 13)
        self.holiday_index = getattr(args, "holiday_index", 14)
        self.wind_dire_vocab = getattr(args, "wind_dire_vocab", 26)
        self.weather_vocab = getattr(args, "weather_vocab", 18)
        self.hour_vocab = getattr(args, "hour_vocab", 25)
        self.weekday_vocab = getattr(args, "weekday_vocab", 8)
        self.holiday_vocab = getattr(args, "holiday_vocab", 3)
        self.wth_embed_dim = args.wth_embed_dim
        self.time_embed_dim = args.time_embed_dim

        self.wind_dire_embed = nn.Embedding(self.wind_dire_vocab, self.wth_embed_dim)
        self.weather_embed = nn.Embedding(self.weather_vocab, self.wth_embed_dim)
        self.hour_embed = nn.Embedding(self.hour_vocab, self.time_embed_dim)
        self.weekday_embed = nn.Embedding(self.weekday_vocab, self.time_embed_dim)
        self.holiday_embed = nn.Embedding(self.holiday_vocab, self.time_embed_dim)

        in_dim = args.s_embed_dim + args.t_embed_dim + self.cont_feat_dim +\
            2 * self.wth_embed_dim + 3 * self.time_embed_dim
        self.head = nn.Sequential(
            Linear3D(in_dim, args.hid_dim),
            self.non_linear
        )
        self.net = nn.Sequential()
        for _ in range(args.hid_layers):
            self.net.append(Linear3D(args.hid_dim, args.hid_dim))
            self.net.append(self.non_linear)
        self.tail = nn.Sequential(Linear3D(args.hid_dim, 3))

    @staticmethod
    def _safe_index_feat(
        feat: th.Tensor, index: int, vocab_size: int
    ) -> th.Tensor:
        if index < 0 or index >= feat.shape[2]:
            return th.zeros(
                (feat.shape[0], feat.shape[1]),
                device=feat.device,
                dtype=th.long,
            )
        index_feat = feat[:, :, index].long()
        return index_feat.clamp(min=0, max=vocab_size - 1)

    def forward(self, st: th.Tensor, feat: th.Tensor):
        # st, feat -> hid_dim
        assert st.ndim == 3 and st.shape[2] == 3
        assert feat.ndim == 3
        assert feat.shape[2] >= self.cont_feat_dim

        con_feat = feat[:, :, :self.cont_feat_dim]
        wind_dire = self._safe_index_feat(
            feat, self.wind_dire_index, self.wind_dire_vocab)
        weather = self._safe_index_feat(
            feat, self.weather_index, self.weather_vocab)
        hour = self._safe_index_feat(feat, self.hour_index, self.hour_vocab)
        wkday = self._safe_index_feat(
            feat, self.weekday_index, self.weekday_vocab)
        is_holiday = self._safe_index_feat(
            feat, self.holiday_index, self.holiday_vocab)

        st_code = self.st_embed(st)
        wind_dire_code = self.wind_dire_embed(wind_dire)
        wth_code = self.weather_embed(weather)
        hour_code = self.hour_embed(hour)
        wkday_code = self.weekday_embed(wkday)
        holiday_code = self.holiday_embed(is_holiday)
        input_tensor = th.concat(
            [st_code, con_feat, wind_dire_code, wth_code, hour_code, wkday_code, holiday_code], dim=2)
        result = self.head(input_tensor)
        result = result + self.net(result)
        result = self.tail(result)
        return result


class RingEstimation(nn.Module):
    def __init__(
        self,
        args,
        device,
    ) -> None:
        super().__init__()

        self.non_linear = get_non_linear(args)
        self.st_embed = get_st_embedding(args, device)
        self.step_embed = nn.Embedding(args.max_step + 1, args.step_embed_dim)

        concat_dim = args.s_embed_dim + args.t_embed_dim
        self.net = nn.TransformerDecoder(
            nn.TransformerDecoderLayer(
                d_model=args.step_embed_dim + concat_dim,
                dim_feedforward=args.dim_feed,
                nhead=args.nhead,
                activation="gelu",
                batch_first=True,
            ),
            num_layers=args.ring_layers,
        )
        self.linear = Linear3D(concat_dim + args.step_embed_dim, 3)

    def forward(self, memory: th.Tensor, end_st: th.Tensor, step: th.Tensor):
        assert memory.shape == end_st.shape, "memory.shape {memory.shape} != \
            end_st.shape{end_st.shape}"
        B, L, C = memory.shape
        assert C == 3, "C = {C} is not 3"

        step_embed = self.step_embed(step).reshape(1, 1, -1).repeat(B, L, 1)
        memory_cat, end_embed_cat = [
            th.concat([self.st_embed(st), step_embed], dim=2)
            for st in (memory, end_st)
        ]
        end_repr = self.net(end_embed_cat, memory_cat)
        output = self.non_linear(end_repr)
        output = self.linear(output)
        return output


class STAttention(nn.Module):
    def __init__(self, args, device) -> None:
        super().__init__()
        st_dim = args.s_embed_dim + args.t_embed_dim
        self.st_embed = get_st_embedding(args, device)
        self.decoder = nn.TransformerDecoder(
            nn.TransformerDecoderLayer(
                d_model=st_dim,
                dim_feedforward=args.dim_feed,
                nhead=args.nhead,
                activation="gelu",
                batch_first=True,
            ),
            num_layers=args.weight_layers,
        )
        self.linear = Linear3D(st_dim, 1)

    def forward(self,
                query_st: th.Tensor,
                ngb_st: th.Tensor):
        weight = self.decoder(tgt=self.st_embed(
            ngb_st), memory=self.st_embed(query_st))
        result = self.linear(weight).squeeze(2).softmax(dim=1)
        return result


class PyramidalInference(nn.Module):
    def __init__(
        self,
        args,
        device
    ) -> None:
        super().__init__()
        self.max_step = args.max_step
        self.device = device

        self.st_embed = get_st_embedding(args, device)
        self.read_out = FeatFusion(args, device)

        self.ring_est = RingEstimation(args, device)
        self.dym_graph = args.dym_graph
        if args.dym_graph:
            self.st_weight = STAttention(args, device)

    def pyramidal_aggregation(self, start_st, start_grad, final_st):
        con_grad_buffer = [start_grad]
        dire_vec = (final_st - start_st) / self.max_step
        dire_vec_norm = th.einsum(
            "blc,bl->blc", dire_vec, th.reciprocal(th.norm(dire_vec, p=2, dim=2)
                                                   ))
        for step in range(self.max_step):
            memory = con_grad_buffer[-1]
            end_st = start_st + dire_vec
            con_grad = self.ring_est(
                memory, end_st, th.tensor(step).to(self.device))
            con_grad_buffer.append(con_grad)
            start_st = end_st
        con_grad_buffer = th.stack(con_grad_buffer)
        cum_grad = con_grad_buffer.sum(dim=0)
        norm_grad = th.einsum("blc,blc->blc", cum_grad, dire_vec_norm)

        # curl
        grad_diff = con_grad_buffer[1:] - con_grad_buffer[:-1]
        jcb_mtx = th.einsum("sblc,sbld->sblcd", grad_diff,
                            th.reciprocal(dire_vec).expand(self.max_step, -1, -1, -1))
        curl_loss = num_curl_loss(jcb_mtx)

        return norm_grad, curl_loss

    def idw_ses(self, dist_mtx: th.Tensor):
        B, L, C = dist_mtx.shape
        s_weight = th.einsum("blc,bl->blc", dist_mtx,
                             dist_mtx.sum(dim=-1).reciprocal())
        t_weight = th.cumprod(
            th.tensor([[0.5]]).repeat(L, C), 0).to(self.device)
        weight = th.einsum("blc,lc->blc", s_weight, t_weight).reshape(B, -1)
        return weight

    def forward(self,
                query_st: th.Tensor,
                ngb_st: th.Tensor,
                ngb_feat: th.Tensor,
                ngb_label: th.Tensor,
                dist: th.Tensor):

        query_st = query_st.unsqueeze(1).repeat(1, ngb_st.shape[1], 1)

        start_st = ngb_st.clone()
        final_st = query_st.clone()

        start_grad = self.read_out(ngb_st, ngb_feat)
        norm_grad, curl_loss = self.pyramidal_aggregation(
            start_st, start_grad, final_st)

        est_labels = norm_grad.sum(dim=2)
        if self.dym_graph:
            st_weight = self.st_weight(query_st, ngb_st)
        else:
            st_weight = self.idw_ses(dist)
        result = th.einsum("bl,bl -> b", (ngb_label + est_labels), st_weight)
        return result, curl_loss


class STNeVF(nn.Module):
    def __init__(self, args, device) -> None:
        super().__init__()
        self.backbone = PyramidalInference(args, device)

    def forward(self, query_info: th.Tensor, ngb_data: th.Tensor, dist: th.Tensor):
        query_st = query_info[:, :3]
        ngb_st = ngb_data[:, :, :3]
        ngb_feat = ngb_data[:, :, 3:-1]
        ngb_label = ngb_data[:, :, -1]
        return self.backbone(query_st, ngb_st, ngb_feat, ngb_label, dist)


def get_model(args, device):
    return STNeVF(args, device).to(device)


def predict(batch_data, model, device, mm_size=0, training=True):
    use_cuda_amp = str(device).startswith("cuda")
    if not mm_size:
        query_data = batch_data["stat"].float().to(
            device, non_blocking=training)
        ngb_data = batch_data["ngb"].float().to(device, non_blocking=training)
        mask = batch_data["mask_index"]
        data_index = batch_data["data_index"]
        dist = batch_data["dist"].float().to(
            device, non_blocking=training)

        query_info = query_data[:, :-1]
        query_label = query_data[:, -1]
        with autocast(device_type="cuda", enabled=use_cuda_amp):
            data_recover, curl_loss = model(query_info, ngb_data, dist)
        return data_recover, curl_loss, query_label, data_index, mask
    else:
        batch_len = len(batch_data["data_index"])
        data_recover = []
        curl_loss = []
        query_label = []
        dist = []
        mask = batch_data["mask_index"]
        data_index = batch_data["data_index"]
        for i in range(int(batch_len/mm_size)+1):
            left_index = int(i*mm_size)
            right_index = int(min((i+1)*mm_size, batch_len))
            if left_index == right_index:
                break
            query_data = batch_data["stat"].float()[left_index:right_index].to(
                device, non_blocking=training)
            ngb_data = batch_data["ngb"].float()[left_index:right_index].to(
                device, non_blocking=training)
            dist = batch_data["dist"].float()[left_index:right_index].to(
                device, non_blocking=training)

            query_info = query_data[:, :-1]
            m_query_label = query_data[:, -1]
            with autocast(device_type="cuda", enabled=use_cuda_amp):
                m_data_recover, m_curl_loss = model(query_info, ngb_data, dist)
            data_recover.append(m_data_recover)
            curl_loss.append(m_curl_loss)
            query_label.append(m_query_label)
        data_recover = th.concat(data_recover)
        curl_loss = th.stack(curl_loss).mean()
        query_label = th.concat(query_label)
        return data_recover, curl_loss, query_label, data_index, mask


if __name__ == "__main__":
    from config import ConfigFactory
    from dataset import get_air_loader_normalizer

    args, msg = ConfigFactory.build()
    print(msg)
    # DEVICE = "cuda" if th.cuda.is_available() else "cpu"
    DEVICE = "cpu"
    MODEL = get_model(args, DEVICE)
    criterion = nn.MSELoss()
    (train_loader, val_loader, test_loader), dm = get_air_loader_normalizer(
        args
    )
    batch_data = next(iter(train_loader))
    data_recover, curl_loss, query_label, data_index, mask = predict(
        batch_data, MODEL, DEVICE, mm_size=args.mm_size)
    loss = criterion(data_recover, query_label)
    pred_label = dm.denorm(
        data_recover.cpu().detach().numpy(), data_index
    )
    label = dm.denorm(
        query_label.cpu().detach().numpy(), data_index)
    print(f"Loss: {loss.item()}")
    print("Finish!")
