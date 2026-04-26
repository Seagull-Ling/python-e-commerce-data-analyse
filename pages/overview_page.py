import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from data_loader import get_overview_stats, get_monthly_sales
import numpy as np

def render_overview_page(df):
    st.title("📊 电商数据分析报告")
    st.markdown("---")
    
    stats = get_overview_stats(df)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 销售GMV",
            value=f"¥{stats['gmv']:,.2f}",
        )
        st.metric(
            label="📦 订单总数",
            value=f"{stats['order_count']:,}",
        )
    
    with col2:
        st.metric(
            label="💵 实际销售额",
            value=f"¥{stats['actual_sales']:,.2f}",
        )
        st.metric(
            label="👥 用户总数",
            value=f"{stats['user_count']:,}",
        )
    
    with col3:
        st.metric(
            label="🛒 平均订单金额",
            value=f"¥{stats['avg_order_value']:,.2f}",
        )
        st.metric(
            label="📉 平均折扣率",
            value=f"{stats['avg_discount']:.1%}",
        )
    
    with col4:
        st.metric(
            label="🔄 退单数量",
            value=f"{stats['chargeback_count']:,}",
        )
        st.metric(
            label="⚠️ 退单率",
            value=f"{stats['chargeback_rate']:.2%}",
        )
    
    st.markdown("---")
    
    st.subheader("📈 销售趋势分析")
    
    monthly = get_monthly_sales(df)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = monthly['month']
    x_ticks_label = ["{}月".format(i) for i in x]
    
    ax.plot(x, monthly['GMV']/10000, label='GMV', color="red", marker='o', linewidth=2)
    ax.plot(x, monthly['销售额']/10000, label='销售额', color="orange", marker='*', linewidth=2)
    ax.plot(x, monthly['不含退单销售额']/10000, label='不含退单', color="blue", marker='.', linewidth=2)
    
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('销售额 (万元)', fontsize=12)
    ax.set_title('各月份销售走势', fontsize=14, color='red')
    ax.set_xticks(x)
    ax.set_xticklabels(x_ticks_label, rotation=45)
    ax.legend(loc='upper left')
    ax.grid(alpha=0.3)
    
    for a, b in zip(x, monthly['GMV']/10000):
        ax.annotate(f'{b:.2f}', xy=(a, b), xytext=(-10, 10), 
                   textcoords='offset points', fontsize=8)
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📋 月度销售数据明细")
    
    monthly_display = monthly.copy()
    monthly_display['GMV'] = monthly_display['GMV'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display['销售额'] = monthly_display['销售额'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display['不含退单销售额'] = monthly_display['不含退单销售额'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display.columns = ['月份', 'GMV', '销售额', '订单数', '不含退单销售额']
    
    st.dataframe(monthly_display)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 关键指标分析")
        
        metrics_data = {
            '指标': ['销售GMV', '实际销售额', '订单总数', '用户总数', '平均订单金额', '退单率'],
            '数值': [
                f"¥{stats['gmv']:,.2f}",
                f"¥{stats['actual_sales']:,.2f}",
                f"{stats['order_count']:,}",
                f"{stats['user_count']:,}",
                f"¥{stats['avg_order_value']:,.2f}",
                f"{stats['chargeback_rate']:.2%}"
            ]
        }
        
        st.table(metrics_data)
    
    with col2:
        st.subheader("💡 业务洞察")
        
        if stats['chargeback_rate'] > 0.15:
            st.warning(f"⚠️ 退单率较高 ({stats['chargeback_rate']:.2%})，建议关注商品质量和用户体验。")
        else:
            st.success(f"✅ 退单率控制良好 ({stats['chargeback_rate']:.2%})。")
        
        if stats['avg_discount'] < 0.9:
            st.info(f"💸 平均折扣率较低 ({stats['avg_discount']:.1%})，促销活动力度有待加强。")
        else:
            st.success(f"💰 平均折扣率适中 ({stats['avg_discount']:.1%})。")
        
        if stats['user_count'] < stats['order_count'] * 0.8:
            st.info(f"👥 复购用户比例较高，用户粘性良好。")
