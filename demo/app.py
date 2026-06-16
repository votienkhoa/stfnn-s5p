"""STFNN PM2.5 Inference Demo — Streamlit app.

Usage:
    cd d:/Code/lastArc
    streamlit run demo/app.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium

from inference import load_model, predict_single
from data_utils import load_korea_data, find_k_neighbors, find_nearest_station


# =============================================================================
# Config
# =============================================================================
ROOT_DIR = Path('d:/Code/lastArc')
CHECKPOINT_PATH = ROOT_DIR / 'STFNN/logs/korea/residual/2026-06-03_14-48-51_without_s5p/model_parameter.pth'
DATA_DIR = ROOT_DIR / 'data/korea/stfnn'
STATIONS_CSV = ROOT_DIR / 'demo/data/korea_stations_demo.csv'

st.set_page_config(
    page_title='Demo suy luận PM2.5 — STFNN',
    layout='wide',
)

# =============================================================================
# Cached loaders
# =============================================================================
@st.cache_resource
def get_data():
    return load_korea_data(data_dir=DATA_DIR, stations_csv=STATIONS_CSV)


@st.cache_resource
def get_model():
    return load_model(CHECKPOINT_PATH, device='cpu')


# =============================================================================
# UI
# =============================================================================
st.title('🌫️ Demo suy luận PM2.5 theo không gian — Residual STFNN')
st.caption(
    'Kiến trúc: **Residual STFNN + Quantize-Embed** (không S5P) | '
    'Dataset: **Korea 612 trạm, năm 2025** | '
    'Khôi phục PM2.5 tại trạm bị che bằng neighbor + correction.'
)

# Load data (with spinner on first call)
with st.spinner('Đang tải dữ liệu và checkpoint...'):
    kd = get_data()
    model = get_model()

# Session state
if 'query_idx' not in st.session_state:
    st.session_state.query_idx = None
if 'last_click' not in st.session_state:
    st.session_state.last_click = None

# =============================================================================
# Sidebar — timestamp picker
# =============================================================================
with st.sidebar:
    st.header('⚙️ Cài đặt suy luận')
    ts_options = kd.timestamps.tz_convert('UTC')
    # Default to mid-year for nicer demo (PM2.5 varies seasonally)
    default_ts_idx = 4000  # ~June 16 UTC
    ts_idx = st.slider(
        'Chọn timestamp',
        min_value=24 + 6 * 4,  # need lookback room
        max_value=len(ts_options) - 1,
        value=default_ts_idx,
        help='Chỉ số timestamp trong tensor (0 = 2025-01-01 00:00 UTC, 8759 = 2025-12-31 23:00 UTC)',
    )
    selected_ts = ts_options[ts_idx]
    st.metric('Thời điểm UTC', selected_ts.strftime('%Y-%m-%d %H:%M'))

    st.markdown('---')
    st.markdown('**Tham số mô hình** (cố định)')
    st.text('k_top (neighbor) = 6')
    st.text('window (lookback) = 6')
    st.text('skip_step = 4 giờ')
    st.text('Lookback ~ 24h trước')

    st.markdown('---')
    st.markdown(
        '💡 **Cách dùng:**\n'
        '1. Click bất kỳ vị trí trên bản đồ\n'
        '2. App snap về trạm gần nhất\n'
        '3. Chọn timestamp ở thanh trên\n'
        '4. Bấm **Chạy dự đoán**'
    )

# =============================================================================
# Main — Map + click handler
# =============================================================================
col_map, col_info = st.columns([2, 1])

with col_map:
    st.subheader('🗺️ Bản đồ trạm quan trắc Korea (612 trạm)')

    # Base map
    m = folium.Map(
        location=[kd.bounds.lat_mean, kd.bounds.lng_mean],
        zoom_start=7,
        tiles='OpenStreetMap',
    )

    # All stations as small blue dots
    for _, s in kd.stations.iterrows():
        folium.CircleMarker(
            location=[s.latitude, s.longitude],
            radius=2,
            color='#3186cc',
            fill=True,
            fill_opacity=0.6,
            popup=f"Trạm idx={s.idx}<br>{s.location_name}",
        ).add_to(m)

    # If a query already chosen, highlight
    if st.session_state.query_idx is not None:
        qi = st.session_state.query_idx
        qs = kd.stations.iloc[qi]
        folium.Marker(
            location=[qs.latitude, qs.longitude],
            icon=folium.Icon(color='red', icon='star', prefix='fa'),
            popup=f'<b>Query:</b> trạm {qi}<br>{qs.location_name}',
        ).add_to(m)

        # Find neighbors at current timestamp
        try:
            sample = find_k_neighbors(qi, ts_idx, kd, k_top=6, window=6, skip_step=4)
            for ni in sample['ngb_index_current']:
                ns = kd.stations.iloc[int(ni)]
                folium.CircleMarker(
                    location=[ns.latitude, ns.longitude],
                    radius=8,
                    color='green',
                    fill=True,
                    fill_opacity=0.8,
                    popup=f'<b>Neighbor:</b> trạm {ni}<br>{ns.location_name}',
                ).add_to(m)
        except Exception as e:
            st.warning(f'Không tìm được neighbor: {e}')

    map_output = st_folium(
        m, width=None, height=500,
        returned_objects=['last_clicked'],
        key='main_map',
    )

    # Handle click
    if map_output.get('last_clicked'):
        click = map_output['last_clicked']
        if click != st.session_state.last_click:
            st.session_state.last_click = click
            qi = find_nearest_station(click['lat'], click['lng'], kd)
            st.session_state.query_idx = qi
            st.rerun()

run_btn = False
with col_info:
    st.subheader('ℹ️ Thông tin truy vấn')
    if st.session_state.query_idx is None:
        st.info('👈 Click vào bản đồ để chọn vị trí.')
    else:
        qi = st.session_state.query_idx
        qs = kd.stations.iloc[qi]
        st.markdown(f'**Trạm truy vấn:** {qi}')
        st.markdown(f'**Tên trạm:** {qs.location_name}')
        st.markdown(f'**Tọa độ:** ({qs.latitude:.4f}°N, {qs.longitude:.4f}°E)')

        true_pm = kd.air_tensor[ts_idx, qi, 0]
        if np.isnan(true_pm):
            st.warning('⚠️ Trạm này không có PM2.5 thật tại thời điểm này.')
        else:
            st.metric('PM2.5 thật (ground truth)', f'{true_pm:.2f} μg/m³')

        st.markdown('---')
        run_btn = st.button('🚀 Chạy dự đoán', type='primary', use_container_width=True)

# =============================================================================
# Inference + result display
# =============================================================================
if st.session_state.query_idx is not None and run_btn:
    qi = st.session_state.query_idx
    with st.spinner('Đang chạy Residual STFNN...'):
        try:
            sample = find_k_neighbors(qi, ts_idx, kd, k_top=6, window=6, skip_step=4)
            result = predict_single(
                model,
                query_info=sample['query_info'],
                ngb_data=sample['ngb_data'],
                dist=sample['dist'],
                pm25_mean=kd.pm25_mean,
                pm25_std=kd.pm25_std,
                device='cpu',
            )
        except Exception as e:
            st.error(f'Lỗi khi suy luận: {e}')
            st.stop()

    st.markdown('---')
    st.subheader('📊 Kết quả suy luận')

    true_pm = kd.air_tensor[ts_idx, qi, 0]
    has_truth = not np.isnan(true_pm)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric('🎯 PM2.5 dự đoán', f'{result.prediction_pm25:.2f} μg/m³')
    c2.metric('⚓ IDW anchor', f'{result.anchor_pm25:.2f} μg/m³')
    delta_sign = '+' if result.correction_pm25 >= 0 else ''
    c3.metric('🧠 Correction Δ', f'{delta_sign}{result.correction_pm25:.2f} μg/m³')
    if has_truth:
        err = result.prediction_pm25 - true_pm
        c4.metric('📏 Sai số (pred − thật)', f'{err:+.2f} μg/m³')
    else:
        c4.metric('PM2.5 thật', 'N/A')

    # Decomposition formula
    st.markdown(
        f'**Phân tách**: '
        f'`prediction = anchor + correction` = '
        f'{result.anchor_pm25:.2f} + ({result.correction_pm25:+.2f}) = '
        f'**{result.prediction_pm25:.2f}** μg/m³'
    )

    # Neighbor details table
    st.markdown('### Chi tiết 6 neighbor được chọn')
    ngb_rows = []
    for k, idx in enumerate(sample['ngb_index_current']):
        ns = kd.stations.iloc[int(idx)]
        true_n = kd.air_tensor[ts_idx, int(idx), 0]
        # Attention weight for this neighbor at current hour = first 6 of attention array
        attn_w = float(result.attention_weights[k])
        ngb_rows.append({
            'Hạng': k + 1,
            'idx': int(idx),
            'Tên trạm': ns.location_name,
            'Khoảng cách (norm)': f'{result.neighbor_distances[k]:.4f}',
            'PM2.5 thật': f'{true_n:.2f}' if not np.isnan(true_n) else 'N/A',
            'Attention (current hour)': f'{attn_w:.4f}',
        })
    st.dataframe(pd.DataFrame(ngb_rows), hide_index=True, use_container_width=True)

    st.caption(
        f'Tổng attention 6 neighbor current hour = {result.attention_weights[:6].sum():.4f} '
        f'(còn lại phân bổ cho 36 neighbor lịch sử = {result.attention_weights[6:].sum():.4f}). '
        f'Attention sum tổng = {result.attention_weights.sum():.4f}'
    )

else:
    st.markdown('---')
    st.info('💡 Click vị trí trên bản đồ và bấm **Chạy dự đoán** để xem kết quả.')
