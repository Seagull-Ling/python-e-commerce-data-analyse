import streamlit as st
import sys
import os

from app_config import set_page_config, sidebar_navigation
from data_loader import load_and_clean_data

from pages.overview_page import render_overview_page
from pages.sales_trend_page import render_sales_trend_page
from pages.channel_page import render_channel_page
from pages.user_behavior_page import render_user_behavior_page
from pages.rfm_page import render_rfm_page
from pages.repurchase_page import render_repurchase_page
from pages.product_page import render_product_page
from pages.anomaly_page import render_anomaly_page
from pages.comparison_page import render_comparison_page

def main():
    set_page_config()
    
    selected_page, data_file = sidebar_navigation()
    
    if not os.path.exists(data_file):
        st.error(f"数据文件不存在: {data_file}")
        st.info("请先运行 generate_test_data.py 生成测试数据")
        return
    
    try:
        df = load_and_clean_data(data_file)
    except Exception as e:
        st.error(f"加载数据时出错: {e}")
        return
    
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"📁 当前数据集: **{data_file}**")
    st.sidebar.markdown(f"📊 数据记录: **{len(df)}** 条")
    
    if selected_page == "report":
        render_overview_page(df)
    
    elif selected_page == "sales_trend":
        render_sales_trend_page(df)
    
    elif selected_page == "channel_source":
        render_channel_page(df)
    
    elif selected_page == "user_behavior":
        render_user_behavior_page(df)
    
    elif selected_page == "rfm":
        render_rfm_page(df)
    
    elif selected_page == "repurchase_rate":
        render_repurchase_page(df)
    
    elif selected_page == "product_analysis":
        render_product_page(df)
    
    elif selected_page == "anomaly_detection":
        render_anomaly_page(df)
    
    elif selected_page == "time_comparison":
        render_comparison_page(df)

if __name__ == "__main__":
    main()
