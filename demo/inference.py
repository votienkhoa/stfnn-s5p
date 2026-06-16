"""STFNN Residual + Quantize-Embed inference module.

Re-implements the model architecture from
STFNN/korea/stfnn_residual_target_korea.ipynb so demo can load checkpoint
and run inference without depending on notebook globals.
"""
from __future__ import annotations

import abc
import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch as th
from torch import nn


# =============================================================================
# Model config (must match training in stfnn_residual_target_korea.ipynb)
# =============================================================================
def build_args() -> argparse.Namespace:
    return argparse.Namespace(
        window=6,
        skip_step=4,
        mask_ratio=0.5,
        k_top=6,
        dim_feed=64,
        dym_graph=True,
        hid_dim=64,
        hid_layers=2,
        max_step=4,
        nhead=1,
        non_linear='gelu',
        ring_layers=3,
        s_embed_dim=2,
        st_embed='simple',
        step_embed_dim=6,
        t_embed_dim=8,
        time_embed_dim=8,
        weight_layers=3,
        wth_embed_dim=16,
        cont_feat_dim=6,
        s5p_vocab=21,
        s5p_embed_dim=8,
        s5p_no2_index=6,
        s5p_co_index=7,
        s5p_aai_index=8,
        s5p_so2_index=9,
        wind_dire_index=10,
        weather_index=11,
        hour_index=12,
        weekday_index=13,
        holiday_index=14,
        wind_dire_vocab=26,
        weather_vocab=18,
        hour_vocab=25,
        weekday_vocab=8,
        holiday_vocab=3,
        eps=1e-6,
    )


# =============================================================================
# Architecture layers (copied from training notebook)
# =============================================================================
def get_non_linear(args):
    if args.non_linear == 'gelu':
        return nn.GELU()
    if args.non_linear == 'selu':
        return nn.SELU()
    raise ValueError(f'Unknown non_linear: {args.non_linear}')


class Linear3D(nn.Module):
    def __init__(self, in_dim, out_dim):
        super().__init__()
        self.linear = nn.Linear(in_dim, out_dim)

    def forward(self, x):
        B, L, C = x.shape
        return self.linear(x.reshape(-1, C)).reshape(B, L, -1)


class BaseSTEmbedding(nn.Module):
    def __init__(self, device):
        super().__init__()
        self.register_buffer('time_period', th.tensor((365.0, 30.5, 7.0, 1.0)) * 24.0)
        if device is not None:
            self.time_period = self.time_period.to(device)

    @abc.abstractmethod
    def forward(self, s_t):
        pass


class SimpleSTEmbedding(BaseSTEmbedding):
    def forward(self, s_t):
        s, t = s_t[:, :, :2], s_t[:, :, -1]
        t_sin = th.sin(2 * th.pi * t.unsqueeze(2) * (1 / self.time_period))
        t_cos = th.cos(2 * th.pi * t.unsqueeze(2) * (1 / self.time_period))
        return th.concat([s, t_sin, t_cos], dim=2)


def get_st_embedding(args, device):
    return {'simple': SimpleSTEmbedding(device)}[args.st_embed]


class FeatFusionQE(nn.Module):
    """Quantize-embed S5P readout. feat layout (15 cols):
    [0:6]=continuous (PM10+meteo), [6:10]=S5P quantized, [10:15]=discrete.
    """
    def __init__(self, args, device):
        super().__init__()
        self.non_linear = get_non_linear(args)
        self.st_embed = get_st_embedding(args, device)
        self.cont_feat_dim = args.cont_feat_dim
        self.s5p_indices = [args.s5p_no2_index, args.s5p_co_index,
                            args.s5p_aai_index, args.s5p_so2_index]
        self.s5p_vocab = args.s5p_vocab
        self.s5p_embed_dim = args.s5p_embed_dim
        self.wind_dire_index = args.wind_dire_index
        self.weather_index = args.weather_index
        self.hour_index = args.hour_index
        self.weekday_index = args.weekday_index
        self.holiday_index = args.holiday_index
        self.wind_dire_vocab = args.wind_dire_vocab
        self.weather_vocab = args.weather_vocab
        self.hour_vocab = args.hour_vocab
        self.weekday_vocab = args.weekday_vocab
        self.holiday_vocab = args.holiday_vocab
        self.wth_embed_dim = args.wth_embed_dim
        self.time_embed_dim = args.time_embed_dim

        self.s5p_embeds = nn.ModuleList([
            nn.Embedding(self.s5p_vocab, self.s5p_embed_dim) for _ in range(4)
        ])
        self.wind_dire_embed = nn.Embedding(self.wind_dire_vocab, self.wth_embed_dim)
        self.weather_embed = nn.Embedding(self.weather_vocab, self.wth_embed_dim)
        self.hour_embed = nn.Embedding(self.hour_vocab, self.time_embed_dim)
        self.weekday_embed = nn.Embedding(self.weekday_vocab, self.time_embed_dim)
        self.holiday_embed = nn.Embedding(self.holiday_vocab, self.time_embed_dim)

        in_dim = (args.s_embed_dim + args.t_embed_dim
                  + self.cont_feat_dim
                  + 4 * self.s5p_embed_dim
                  + 2 * self.wth_embed_dim
                  + 3 * self.time_embed_dim)
        self.head = nn.Sequential(Linear3D(in_dim, args.hid_dim), self.non_linear)
        self.net = nn.Sequential()
        for _ in range(args.hid_layers):
            self.net.append(Linear3D(args.hid_dim, args.hid_dim))
            self.net.append(self.non_linear)
        self.tail = nn.Sequential(Linear3D(args.hid_dim, 3))

    @staticmethod
    def _safe_index_feat(feat, index, vocab_size):
        if index < 0 or index >= feat.shape[2]:
            return th.zeros((feat.shape[0], feat.shape[1]), device=feat.device, dtype=th.long)
        return feat[:, :, index].long().clamp(min=0, max=vocab_size - 1)

    def forward(self, st, feat):
        con_feat = feat[:, :, :self.cont_feat_dim]
        s5p_codes = [self.s5p_embeds[i](self._safe_index_feat(feat, idx, self.s5p_vocab))
                     for i, idx in enumerate(self.s5p_indices)]
        wind_dire = self._safe_index_feat(feat, self.wind_dire_index, self.wind_dire_vocab)
        weather = self._safe_index_feat(feat, self.weather_index, self.weather_vocab)
        hour = self._safe_index_feat(feat, self.hour_index, self.hour_vocab)
        wkday = self._safe_index_feat(feat, self.weekday_index, self.weekday_vocab)
        is_holiday = self._safe_index_feat(feat, self.holiday_index, self.holiday_vocab)
        st_code = self.st_embed(st)
        input_tensor = th.concat([
            st_code, con_feat, *s5p_codes,
            self.wind_dire_embed(wind_dire),
            self.weather_embed(weather),
            self.hour_embed(hour),
            self.weekday_embed(wkday),
            self.holiday_embed(is_holiday),
        ], dim=2)
        result = self.head(input_tensor)
        result = result + self.net(result)
        return self.tail(result)


class RingEstimation(nn.Module):
    def __init__(self, args, device):
        super().__init__()
        self.non_linear = get_non_linear(args)
        self.st_embed = get_st_embedding(args, device)
        self.step_embed = nn.Embedding(args.max_step + 1, args.step_embed_dim)
        concat_dim = args.s_embed_dim + args.t_embed_dim
        self.net = nn.TransformerDecoder(
            nn.TransformerDecoderLayer(
                d_model=args.step_embed_dim + concat_dim,
                dim_feedforward=args.dim_feed, nhead=args.nhead,
                activation='gelu', batch_first=True),
            num_layers=args.ring_layers)
        self.linear = Linear3D(concat_dim + args.step_embed_dim, 3)

    def forward(self, memory, end_st, step):
        B, L, _ = memory.shape
        step_embed = self.step_embed(step).reshape(1, 1, -1).repeat(B, L, 1)
        memory_cat, end_embed_cat = [
            th.concat([self.st_embed(st), step_embed], dim=2)
            for st in (memory, end_st)
        ]
        end_repr = self.net(end_embed_cat, memory_cat)
        return self.linear(self.non_linear(end_repr))


class STAttention(nn.Module):
    def __init__(self, args, device):
        super().__init__()
        st_dim = args.s_embed_dim + args.t_embed_dim
        self.st_embed = get_st_embedding(args, device)
        self.decoder = nn.TransformerDecoder(
            nn.TransformerDecoderLayer(
                d_model=st_dim, dim_feedforward=args.dim_feed, nhead=args.nhead,
                activation='gelu', batch_first=True),
            num_layers=args.weight_layers)
        self.linear = Linear3D(st_dim, 1)

    def forward(self, query_st, ngb_st):
        weight = self.decoder(tgt=self.st_embed(ngb_st), memory=self.st_embed(query_st))
        return self.linear(weight).squeeze(2).softmax(dim=1)


def remove_finite(x):
    return th.where(~(x.isfinite()), th.zeros_like(x), x)


def num_curl_loss(jcb_mtx):
    s_error = remove_finite(jcb_mtx - jcb_mtx.permute(0, 1, 2, 4, 3)).square()
    return s_error.sum(dim=-1).sum(dim=-1).median()


class PyramidalInferenceRT(nn.Module):
    """Residual-target Pyramidal Inference.
    result = FIXED Spatial IDW (current-hour) + learned correction.
    """
    def __init__(self, args, device):
        super().__init__()
        self.max_step = args.max_step
        self.device = device
        self.eps = float(args.eps)
        self.st_embed = get_st_embedding(args, device)
        self.read_out = FeatFusionQE(args, device)
        self.ring_est = RingEstimation(args, device)
        self.dym_graph = args.dym_graph
        if args.dym_graph:
            self.st_weight = STAttention(args, device)

    def pyramidal_aggregation(self, start_st, start_grad, final_st):
        con_grad_buffer = [start_grad]
        dire_vec = (final_st - start_st) / self.max_step
        dire_vec_norm = th.einsum('blc,bl->blc', dire_vec,
                                  th.reciprocal(th.norm(dire_vec, p=2, dim=2)))
        for step in range(self.max_step):
            memory = con_grad_buffer[-1]
            end_st = start_st + dire_vec
            con_grad = self.ring_est(memory, end_st,
                                     th.tensor(step, device=memory.device, dtype=th.long))
            con_grad_buffer.append(con_grad)
            start_st = end_st
        con_grad_buffer = th.stack(con_grad_buffer)
        cum_grad = con_grad_buffer.sum(dim=0)
        norm_grad = th.einsum('blc,blc->blc', cum_grad, dire_vec_norm)
        grad_diff = con_grad_buffer[1:] - con_grad_buffer[:-1]
        jcb_mtx = th.einsum('sblc,sbld->sblcd', grad_diff,
                            th.reciprocal(dire_vec).expand(self.max_step, -1, -1, -1))
        return norm_grad, num_curl_loss(jcb_mtx)

    def idw_spatial_baseline(self, dist_mtx):
        """Current-hour spatial IDW (squared dist input).
        Returns flattened weights [B, (window+1)*k_top]; only first k_top non-zero."""
        B, W1, K = dist_mtx.shape
        cur = dist_mtx[:, 0, :]
        euclid = th.sqrt(cur + self.eps)
        inv = th.reciprocal(euclid + self.eps)
        w_cur = inv / inv.sum(dim=1, keepdim=True).clamp_min(self.eps)
        w = th.zeros(B, W1 * K, device=dist_mtx.device, dtype=dist_mtx.dtype)
        w[:, :K] = w_cur
        return w

    def forward(self, query_st, ngb_st, ngb_feat, ngb_label, dist):
        query_st = query_st.unsqueeze(1).repeat(1, ngb_st.shape[1], 1)
        start_st = ngb_st.clone()
        final_st = query_st.clone()
        start_grad = self.read_out(ngb_st, ngb_feat)
        norm_grad, curl_loss = self.pyramidal_aggregation(start_st, start_grad, final_st)
        est_labels = norm_grad.sum(dim=2)

        idw_weight = self.idw_spatial_baseline(dist)
        baseline = th.einsum('bl,bl->b', ngb_label, idw_weight)
        if self.dym_graph:
            st_weight = self.st_weight(query_st, ngb_st)
        else:
            st_weight = idw_weight
        correction = th.einsum('bl,bl->b', est_labels, st_weight)
        result = baseline + correction
        return result, baseline, correction, st_weight, curl_loss


class STNeVF_RT(nn.Module):
    def __init__(self, args, device):
        super().__init__()
        self.backbone = PyramidalInferenceRT(args, device)

    def forward(self, query_info, ngb_data, dist):
        query_st = query_info[:, :3]
        ngb_st = ngb_data[:, :, :3]
        ngb_feat = ngb_data[:, :, 3:-1]
        ngb_label = ngb_data[:, :, -1]
        return self.backbone(query_st, ngb_st, ngb_feat, ngb_label, dist)


# =============================================================================
# Public API
# =============================================================================
@dataclass
class InferenceResult:
    prediction_pm25: float       # final PM2.5 prediction (denormalized)
    anchor_pm25: float           # Spatial IDW baseline (denormalized)
    correction_pm25: float       # learned correction (denormalized delta)
    neighbor_indices: np.ndarray # (k_top,) station indices used as current-hour neighbors
    neighbor_distances: np.ndarray  # (k_top,) Euclidean distance in normalized coord space
    attention_weights: np.ndarray   # ((window+1)*k_top,) learned attention over all neighbors


def load_model(checkpoint_path: str | Path, device: str = 'cpu') -> STNeVF_RT:
    args = build_args()
    model = STNeVF_RT(args, th.device(device))
    state = th.load(checkpoint_path, map_location=device, weights_only=True)
    if isinstance(state, dict) and 'state_dict' in state:
        state = state['state_dict']
    model.load_state_dict(state)
    model.eval()
    return model


def predict_single(
    model: STNeVF_RT,
    query_info: np.ndarray,   # (3,) — xy_norm + time_index
    ngb_data: np.ndarray,     # ((window+1)*k_top, 19) — xy + time + 16 features (last col is normalized pm25)
    dist: np.ndarray,         # (window+1, k_top) — squared Euclidean dist in normalized space
    pm25_mean: float,
    pm25_std: float,
    device: str = 'cpu',
) -> InferenceResult:
    """Forward pass for a SINGLE query. All inputs already prepared (normalized)."""
    dev = th.device(device)
    qi = th.from_numpy(query_info.astype(np.float32)).unsqueeze(0).to(dev)
    nb = th.from_numpy(ngb_data.astype(np.float32)).unsqueeze(0).to(dev)
    ds = th.from_numpy(dist.astype(np.float32)).unsqueeze(0).to(dev)

    with th.no_grad():
        pred_norm, baseline_norm, correction_norm, st_weight, _ = model(qi, nb, ds)

    # Denormalize: y_real = y_norm * std + mean
    pred_real = float(pred_norm.item()) * pm25_std + pm25_mean
    anchor_real = float(baseline_norm.item()) * pm25_std + pm25_mean
    correction_real = float(correction_norm.item()) * pm25_std

    # Distance (squared → Euclidean) for current-hour neighbors
    k_top = dist.shape[1]
    cur_dist = np.sqrt(dist[0])  # (k_top,) Euclidean dist

    return InferenceResult(
        prediction_pm25=pred_real,
        anchor_pm25=anchor_real,
        correction_pm25=correction_real,
        neighbor_indices=np.arange(k_top),  # filled by caller after lookup
        neighbor_distances=cur_dist,
        attention_weights=st_weight.squeeze(0).cpu().numpy(),
    )
