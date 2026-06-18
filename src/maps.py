"""상품 위치 지도(pydeck) 빌더. Carto 베이스맵이라 별도 지도 토큰이 필요 없다."""

import pandas as pd
import pydeck as pdk

from src import config, components

_MARKER_RGBA = [8, 166, 107, 210]

_TOOLTIP = {
    "html": "<b>{name}</b><br/>🏪 {store}<br/>💰 {price}<br/>📍 {campus} · {dday}",
    "style": {"backgroundColor": config.GREEN_DARK, "color": "white", "fontSize": "12px"},
}


def _row(p):
    lat, lon = components.product_latlon(p)
    seller = p["seller_name"] if "seller_name" in p.keys() else ""
    return {
        "lat": lat,
        "lon": lon,
        "name": p["name"],
        "store": seller,
        "price": components.won(p["sale_price"]),
        "campus": p["campus"] or "-",
        "dday": components.dday_text(p["expiry_date"]),
    }


def products_deck(products, zoom=11, height=520):
    df = pd.DataFrame([_row(p) for p in products])
    view = pdk.ViewState(
        latitude=float(df["lat"].mean()),
        longitude=float(df["lon"].mean()),
        zoom=zoom,
        pitch=0,
    )
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position="[lon, lat]",
        get_fill_color=_MARKER_RGBA,
        get_radius=60,
        pickable=True,
        radius_min_pixels=3,
        radius_max_pixels=14,
        stroked=True,
        get_line_color=[255, 255, 255],
        line_width_min_pixels=1,
    )
    return pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        tooltip=_TOOLTIP,
        map_provider="carto",
        map_style="light",
        height=height,
    )


def single_deck(product, zoom=14, height=280):
    return products_deck([product], zoom=zoom, height=height)
