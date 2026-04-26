import streamlit as st
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.font_manager import fontManager

def set_matplotlib_chinese():
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun', 'KaiTi', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False

def set_page_config():
    st.set_page_config(
        page_title="电商数据分析系统",
        page_icon="🛒",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    set_matplotlib_chinese()
    
    hide_streamlit_style = """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    .css-10trblm {text-align: center;}
    div.block-container {padding-top: 1rem;}
    </style>
    """
    st.markdown(hide_streamlit_style, unsafe_allow_html=True)

def sidebar_navigation():
    st.sidebar.title("🛒 电商数据分析系统")
    
    menu_options = {
        "📊 数据分析报告": "report",
        "📈 销售趋势分析": "sales_trend",
        "🌐 渠道来源分析": "channel_source",
        "👤 用户行为分析": "user_behavior",
        "💎 RFM模型分析": "rfm",
        "🔄 复购率分析": "repurchase_rate",
        "📊 商品销售分析": "product_analysis",
        "⚠️ 异常交易检测": "anomaly_detection",
        "📉 时间对比分析": "time_comparison"
    }
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📁 选择数据集")
    
    data_files = {
        "2020年测试数据 (1000条)": "data/order2020_1.xlsx",
        "2024年测试数据 (1000条)": "data/order2024_1.xlsx",
        "2025年测试数据 (1000条)": "data/order2025_1.xlsx"
    }
    
    selected_data = st.sidebar.selectbox(
        "请选择要分析的数据集",
        list(data_files.keys()),
        index=0
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 功能模块")
    
    selected_page = st.sidebar.radio(
        "请选择分析模块",
        list(menu_options.keys()),
        index=0
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ 关于")
    st.sidebar.info(
        "本系统基于Streamlit构建，支持电商数据的多维度分析，包括销售趋势、用户行为、RFM模型、异常检测等功能。"
    )
    
    return menu_options[selected_page], data_files[selected_data]
