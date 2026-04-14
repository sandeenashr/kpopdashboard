import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

from dataset import load_sales_data

DATA_PATH = Path(__file__).parent / "kpop_sales_sample.csv"


def filter_last_decade(df: pd.DataFrame) -> pd.DataFrame:
    current_year = pd.Timestamp.now().year
    decade_start = current_year - 9
    return df[df["year"].between(decade_start, current_year)]


def format_sales(value: float) -> str:
    return f"{value:,.2f}M"


def calculate_growth(df: pd.DataFrame, value_col: str) -> float | None:
    yearly = df.groupby("year")[value_col].sum().sort_index()
    if len(yearly) < 2:
        return None
    return ((yearly.iloc[-1] - yearly.iloc[0]) / yearly.iloc[0] * 100) if yearly.iloc[0] != 0 else None


def calculate_cagr(df: pd.DataFrame, value_col: str) -> float | None:
    """Calculate Compound Annual Growth Rate."""
    yearly = df.groupby("year")[value_col].sum().sort_index()
    if len(yearly) < 2:
        return None
    start_value = yearly.iloc[0]
    end_value = yearly.iloc[-1]
    years = len(yearly) - 1
    if start_value <= 0:
        return None
    return ((end_value / start_value) ** (1 / years) - 1) * 100


def calculate_market_concentration(sales: pd.Series) -> float:
    """Calculate Herfindahl-Hirschman Index for market concentration."""
    total = sales.sum()
    if total == 0:
        return 0
    shares = (sales / total) ** 2
    return shares.sum() * 10000  # Scale to 0-10000


def create_artist_timeline_chart(data: pd.DataFrame) -> go.Figure:
    """Create a line chart showing artist sales over time."""
    fig = px.line(
        data,
        x="year",
        y="sales_millions",
        color="artist",
        markers=True,
        title="Artist Sales Timeline",
        labels={"sales_millions": "Sales (Millions USD)", "year": "Year"},
    )
    fig.update_traces(
        hovertemplate="<b>%{fullData.name}</b><br>Year: %{x}<br>Sales: %{y:.2f}M USD<br><extra></extra>"
    )
    fig.update_layout(
        hovermode="x unified",
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=60, b=40, l=40, r=20),
    )
    fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    return fig


def create_growth_chart(data: pd.DataFrame) -> go.Figure:
    """Create a bar chart of top growing artists."""
    growth_data = []
    for artist in data["artist"].unique():
        artist_data = data[data["artist"] == artist]
        growth = calculate_growth(artist_data, "sales_millions")
        if growth is not None:
            growth_data.append({"artist": artist, "growth_rate": growth})
    
    if not growth_data:
        return go.Figure().update_layout(title="No growth data available")
    
    growth_df = pd.DataFrame(growth_data).sort_values("growth_rate", ascending=False).head(10)
    fig = px.bar(
        growth_df,
        x="artist",
        y="growth_rate",
        title="Top 10 Growing Artists (Decade Growth Rate)",
        labels={"growth_rate": "Growth Rate (%)", "artist": "Artist"},
        color="growth_rate",
        color_continuous_scale=["#f9a8d4", "#fb7185", "#c084fc"],
    )
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Growth: %{y:.1f}%<br><extra></extra>"
    )
    fig.update_layout(
        hovermode="x unified",
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=60, b=40, l=40, r=20),
    )
    fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    return fig


def create_correlation_chart(data: pd.DataFrame) -> go.Figure:
    """Create a heatmap of correlations between metrics."""
    # Calculate correlations
    corr_data = data[["sales_millions"]].copy()
    corr_data["albums_per_artist"] = data.groupby("artist")["album"].transform("count")
    corr_data["year_numeric"] = data["year"]
    
    corr_matrix = corr_data.corr()
    
    fig = px.imshow(
        corr_matrix,
        text_auto=True,
        title="Correlation Matrix",
        color_continuous_scale=["#f9a8d4", "#fb7185", "#c084fc"],
    )
    fig.update_layout(
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=50, b=30, l=20, r=20),
    )
    return fig


def create_sales_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        data,
        x="artist",
        y="sales_millions",
        title="Total Sales by Artist",
        labels={"sales_millions": "Sales (Millions USD)", "artist": "Artist"},
        color="sales_millions",
        color_continuous_scale=["#fde68a", "#fb7185", "#a78bfa"],
    )
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Sales: %{y:.2f}M USD<br><extra></extra>"
    )
    fig.update_layout(
        hovermode="x unified",
        showlegend=False,
        height=400,
        xaxis_tickangle=-45,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=60, b=40, l=40, r=20),
    )
    fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    return fig


def create_trend_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.line(
        data,
        x="year",
        y="sales_millions",
        markers=True,
        title="Yearly Sales Trend",
        labels={"sales_millions": "Sales (Millions USD)", "year": "Year"},
    )
    fig.update_traces(
        line=dict(color="#ec4899", width=3),
        marker=dict(size=8, color="#8b5cf6"),
        hovertemplate="<b>Year %{x}</b><br>Sales: %{y:.2f}M USD<br><extra></extra>"
    )
    fig.update_layout(
        hovermode="x unified",
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=60, b=40, l=40, r=20),
    )
    fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    return fig


def create_region_chart(data: pd.DataFrame) -> go.Figure:
    region_sales = data.groupby("region", as_index=False)["sales_millions"].sum().sort_values("sales_millions", ascending=True)
    fig = px.bar(
        region_sales,
        y="region",
        x="sales_millions",
        orientation="h",
        title="Sales by Region",
        labels={"sales_millions": "Sales (Millions USD)"},
        color="sales_millions",
        color_continuous_scale=["#f9a8d4", "#fb7185", "#c084fc"],
    )
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Sales: %{x:.2f}M USD<br><extra></extra>"
    )
    fig.update_layout(
        hovermode="y unified",
        showlegend=False,
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=50, b=30, l=35, r=20),
    )
    fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
    return fig


def create_market_share_chart(data: pd.DataFrame) -> go.Figure:
    artist_sales = data.groupby("artist", as_index=False)["sales_millions"].sum()
    fig = px.pie(
        artist_sales,
        values="sales_millions",
        names="artist",
        title="Market Share by Artist",
        hole=0.3,
        color_discrete_sequence=["#ec4899", "#8b5cf6", "#38bdf8", "#34d399", "#f472b6", "#fbbf24"],
    )
    fig.update_traces(
        textfont_color="#0f172a",
        marker=dict(line=dict(color="#ffffff", width=1)),
        hovertemplate="<b>%{label}</b><br>Sales: %{value:.2f}M USD<br>Share: %{percent}<br><extra></extra>"
    )
    fig.update_layout(
        height=400,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#0f172a",
        margin=dict(t=55, b=25, l=20, r=20),
    )
    return fig


def inject_custom_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #fff1f5 0%, #f8f1ff 52%, #eef2ff 100%);
            color: #0f172a;
        }
        .stButton>button {
            background: linear-gradient(90deg, #ec4899, #8b5cf6);
            color: white;
            border: none;
            box-shadow: 0 12px 30px rgba(236, 72, 153, 0.18);
        }
        .stSidebar {
            background: rgba(255, 255, 255, 0.98);
            color: #0f172a;
            border-right: 1px solid rgba(209, 213, 219, 0.5);
        }
        .stSidebar .css-1d391kg {
            background: rgba(255, 255, 255, 0.98);
        }
        .big-title {
            font-size: 3rem;
            margin-bottom: 0.1rem;
            color: #0f172a;
        }
        .subtitle {
            color: #475569;
            margin-top: 0;
            margin-bottom: 1.8rem;
            font-size: 1.05rem;
        }
        .insight-box {
            background: rgba(255, 255, 255, 0.96);
            border-radius: 20px;
            padding: 24px;
            color: #0f172a;
            border: 1px solid rgba(236, 72, 153, 0.2);
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.08);
        }
        .insight-box h4 {
            color: #db2777;
            margin-bottom: 0.5rem;
        }
        .stDataFrame table {
            color: #0f172a;
        }
        .stDataFrame th {
            color: #0f172a;
            background-color: rgba(241, 245, 249, 0.95);
        }
        .stDataFrame td {
            color: #0f172a;
            background-color: rgba(255, 255, 255, 0.95);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def create_insight_boxes(filtered: pd.DataFrame, sales_by_artist: pd.DataFrame, sales_by_year: pd.DataFrame) -> tuple[str, str, str]:
    top_artist = sales_by_artist.iloc[0]
    best_year = sales_by_year.loc[sales_by_year["sales_millions"].idxmax(), "year"]
    top_region = filtered.groupby("region", as_index=False)["sales_millions"].sum().sort_values("sales_millions", ascending=False).iloc[0]

    top_artist_text = f"<strong>{top_artist['artist']}</strong> with {format_sales(top_artist['sales_millions'])} total sales."
    top_year_text = f"Best year: <strong>{int(best_year)}</strong> with strong decade momentum."
    top_region_text = f"Top region: <strong>{top_region['region']}</strong> generating {format_sales(top_region['sales_millions'])}."
    return top_artist_text, top_year_text, top_region_text


def main():
    st.set_page_config(page_title="K-Pop Sales Dashboard", layout="wide", initial_sidebar_state="expanded")
    inject_custom_styles()

    st.markdown(
        "<div class='insight-box'><h1 class='big-title'>🎵 K-Pop Sales Dashboard</h1><p class='subtitle'>A dynamic dashboard that makes it easy to explore K-pop record sales across the last decade.</p></div>",
        unsafe_allow_html=True,
    )

    try:
        df = load_sales_data(DATA_PATH)
    except FileNotFoundError:
        st.error(f"Dataset not found at {DATA_PATH}. Please add your CSV file or use the sample dataset.")
        return
    except Exception as exc:
        st.error(f"Unable to load data: {exc}")
        return

    uploaded_file = st.sidebar.file_uploader("Upload your own sales CSV", type=["csv"])
    if uploaded_file:
        try:
            df = load_sales_data(uploaded_file)
            st.sidebar.success("Loaded custom dataset successfully.")
        except Exception as exc:
            st.sidebar.error(f"Unable to load uploaded file: {exc}")
            return

    df = filter_last_decade(df)
    if df.empty:
        st.warning("No data is available for the last decade. Check the dataset and year values.")
        return

    artists = sorted(df["artist"].unique())
    regions = sorted(df["region"].unique())
    years = sorted(df["year"].dropna().astype(int).unique())

    with st.sidebar:
        st.header("Filters")
        artist_search = st.text_input("Search artists", placeholder="Type to filter the artist list")
        if artist_search:
            artists = [artist for artist in artists if artist_search.lower() in artist.lower()]

        selected_artists = st.multiselect(
            "Select artists",
            artists,
            default=artists if len(artists) <= 6 else artists[:6],
            help="Limit the dashboard to artists you care about.",
        )
        selected_regions = st.multiselect(
            "Select regions",
            regions,
            default=regions,
            help="Filter sales by region.",
        )
        year_range = st.slider(
            "Year range",
            min_value=int(years[0]),
            max_value=int(years[-1]),
            value=(int(years[0]), int(years[-1])),
            help="Choose the decade range to visualize.",
        )

        st.markdown("---")
        st.write("**Tip:** use the search box to quickly find a specific artist.")
        st.write("Upload your own file with columns: `artist`, `album`, `year`, `sales_millions`, `region`.")

    if not selected_artists:
        st.warning("Pick at least one artist from the filter panel.")
        return

    filtered = df[
        df["artist"].isin(selected_artists)
        & df["region"].isin(selected_regions)
        & df["year"].between(year_range[0], year_range[1])
    ]

    if filtered.empty:
        st.warning("No rows match the selected filters. Try widening the year range or selecting more artists/regions.")
        return

    total_sales = filtered["sales_millions"].sum()
    unique_artists = filtered["artist"].nunique()
    unique_albums = filtered["album"].nunique()
    avg_sales_per_album = filtered["sales_millions"].mean()
    growth_rate = calculate_growth(filtered, "sales_millions")

    sales_by_artist = filtered.groupby("artist", as_index=False)["sales_millions"].sum().sort_values("sales_millions", ascending=False)
    sales_by_year = filtered.groupby("year", as_index=False)["sales_millions"].sum().sort_values("year")

    top_artist_text, top_year_text, top_region_text = create_insight_boxes(filtered, sales_by_artist, sales_by_year)
    with st.container():
        st.markdown(
            f"<div class='insight-box'><h4>Key Insights</h4><ul><li>{top_artist_text}</li><li>{top_year_text}</li><li>{top_region_text}</li></ul></div>",
            unsafe_allow_html=True,
        )

    col1, col2, col3, col4, col5 = st.columns(5, gap="large")
    col1.metric("Total Sales", format_sales(total_sales), delta=None)
    col2.metric("Artists", unique_artists)
    col3.metric("Albums", unique_albums)
    col4.metric("Avg / Album", format_sales(avg_sales_per_album))
    col5.metric("Growth", f"{growth_rate:.1f}%" if growth_rate else "N/A")

    tab1, tab2, tab3 = st.tabs(["Overview", "Charts", "Dataset"])

    with tab1:
        st.subheader("Sales overview")
        st.markdown(
            "Use the filters to tune the dataset, then explore how top artists and regions compare over time.")
        left, right = st.columns(2)
        with left:
            st.plotly_chart(create_sales_chart(sales_by_artist), use_container_width=True)
            st.write("**Total Sales by Artist**: Bar chart showing the cumulative sales for each artist in the selected filters. Hover for exact values.")
        with right:
            st.plotly_chart(create_market_share_chart(sales_by_artist), use_container_width=True)
            st.write("**Market Share by Artist**: Pie chart displaying the percentage of total sales contributed by each artist.")

    with tab2:
        st.subheader("Interactive charts")
        st.plotly_chart(create_trend_chart(sales_by_year), use_container_width=True)
        st.write("**Yearly Sales Trend**: Line chart tracking total sales across years. Shows growth patterns over time.")
        st.markdown("### Region and distribution")
        left, right = st.columns(2)
        with left:
            st.plotly_chart(create_region_chart(filtered), use_container_width=True)
            st.write("**Sales by Region**: Horizontal bar chart comparing sales performance across different regions.")
        with right:
            artist_region = filtered.groupby(["artist", "region"], as_index=False)["sales_millions"].sum().sort_values("sales_millions", ascending=False).head(10)
            fig = px.bar(
                artist_region,
                x="artist",
                y="sales_millions",
                color="region",
                barmode="group",
                title="Top Artist-Region Combinations",
                labels={"sales_millions": "Sales (Millions USD)"},
                hover_data={"region": True},
            )
            fig.update_traces(
                hovertemplate="<b>%{x}</b><br>Region: %{customdata}<br>Sales: %{y:.2f}M USD<br><extra></extra>"
            )
            fig.update_layout(
                height=400,
                dragmode=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#0f172a",
                margin=dict(t=60, b=40, l=40, r=20),
            )
            fig.update_xaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
            fig.update_yaxes(fixedrange=True, gridcolor="rgba(203,213,225,0.45)", linecolor="rgba(148,163,184,0.5)", tickfont=dict(color="#0f172a"))
            st.plotly_chart(fig, use_container_width=True)
            st.write("**Top Artist-Region Combinations**: Grouped bar chart showing the best-performing artist-region pairs.")

    with tab3:
        st.subheader("Detailed data")
        st.markdown("Top 10 albums by sales")
        top_albums = filtered.sort_values("sales_millions", ascending=False).head(10)
        top_albums_display = top_albums[["artist", "album", "year", "region", "sales_millions"]].copy()
        top_albums_display.index = top_albums_display.index.astype(int) + 1
        st.dataframe(top_albums_display, use_container_width=True)
        st.write("**Top 10 Albums**: Table of the highest-selling albums based on your filters, ranked by sales.")
        st.markdown("---")
        st.write("Full filtered dataset")
        st.dataframe(
            filtered.sort_values(["year", "sales_millions"], ascending=[False, False]).reset_index(drop=True),
            use_container_width=True,
        )
        st.write("**Full Dataset**: Complete list of all albums matching your current filters, sorted by year and sales.")


if __name__ == "__main__":
    main()
