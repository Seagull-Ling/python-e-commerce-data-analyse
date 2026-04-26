import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import get_monthly_sales

def render_sales_trend_page(df):
    st.title("📈 销售趋势分析")
    st.markdown("---")
    
    monthly = get_monthly_sales(df)
    
    st.subheader("📊 销售趋势图")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        chart_type = st.radio(
            "选择图表类型",
            ["折线图", "柱状图", "面积图"],
            index=0
        )
        
        metrics_to_show = st.multiselect(
            "选择显示指标",
            ["GMV", "销售额", "不含退单销售额", "订单数"],
            default=["GMV", "销售额"]
        )
    
    with col2:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        x = monthly['month']
        x_ticks_label = ["{}月".format(i) for i in x]
        
        colors = {'GMV': 'red', '销售额': 'orange', '不含退单销售额': 'blue', '订单数': 'green'}
        markers = {'GMV': 'o', '销售额': '*', '不含退单销售额': '.', '订单数': '^'}
        
        if chart_type == "折线图":
            for metric in metrics_to_show:
                if metric == "订单数":
                    ax2 = ax.twinx()
                    ax2.plot(x, monthly[metric], label=metric, color=colors[metric], 
                            marker=markers[metric], linewidth=2, linestyle='--')
                    ax2.set_ylabel('订单数', color=colors[metric], fontsize=12)
                    ax2.tick_params(axis='y', labelcolor=colors[metric])
                else:
                    ax.plot(x, monthly[metric]/10000, label=f'{metric} (万元)', 
                           color=colors[metric], marker=markers[metric], linewidth=2)
            
            ax.set_xlabel('月份', fontsize=12)
            ax.set_ylabel('金额 (万元)', fontsize=12)
            ax.set_title('销售趋势分析', fontsize=14, color='red')
            ax.set_xticks(x)
            ax.set_xticklabels(x_ticks_label, rotation=45)
            ax.legend(loc='upper left')
            ax.grid(alpha=0.3)
            
            for metric in metrics_to_show:
                if metric != "订单数":
                    for a, b in zip(x, monthly[metric]/10000):
                        ax.annotate(f'{b:.1f}', xy=(a, b), xytext=(-5, 8), 
                                   textcoords='offset points', fontsize=7)
        
        elif chart_type == "柱状图":
            width = 0.25
            x_pos = range(len(x))
            
            for i, metric in enumerate([m for m in metrics_to_show if m != "订单数"]):
                ax.bar([p + width*i for p in x_pos], monthly[metric]/10000, 
                      width=width, label=f'{metric} (万元)', color=colors[metric], alpha=0.8)
            
            ax.set_xlabel('月份', fontsize=12)
            ax.set_ylabel('金额 (万元)', fontsize=12)
            ax.set_title('各月份销售对比', fontsize=14, color='red')
            ax.set_xticks([p + width*(len([m for m in metrics_to_show if m != "订单数"])-1)/2 for p in x_pos])
            ax.set_xticklabels(x_ticks_label, rotation=45)
            ax.legend(loc='upper left')
            ax.grid(alpha=0.3, axis='y')
        
        else:
            for metric in [m for m in metrics_to_show if m != "订单数"]:
                ax.fill_between(x, monthly[metric]/10000, label=f'{metric} (万元)', 
                               color=colors[metric], alpha=0.5)
            
            ax.set_xlabel('月份', fontsize=12)
            ax.set_ylabel('金额 (万元)', fontsize=12)
            ax.set_title('销售趋势面积图', fontsize=14, color='red')
            ax.set_xticks(x)
            ax.set_xticklabels(x_ticks_label, rotation=45)
            ax.legend(loc='upper left')
            ax.grid(alpha=0.3)
        
        st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📋 销售数据明细")
    
    monthly_display = monthly.copy()
    monthly_display['GMV'] = monthly_display['GMV'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display['销售额'] = monthly_display['销售额'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display['不含退单销售额'] = monthly_display['不含退单销售额'].apply(lambda x: f"¥{x:,.2f}")
    monthly_display.columns = ['月份', 'GMV', '销售额', '订单数', '不含退单销售额']
    
    st.dataframe(monthly_display)
    
    st.markdown("---")
    
    st.subheader("📊 销售增长率分析")
    
    monthly['GMV增长率'] = monthly['GMV'].pct_change() * 100
    monthly['销售额增长率'] = monthly['销售额'].pct_change() * 100
    monthly['订单数增长率'] = monthly['订单数'].pct_change() * 100
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = monthly['month'][1:]
    ax.bar([p - 0.25 for p in x], monthly['GMV增长率'].iloc[1:], width=0.25, label='GMV增长率', color='red', alpha=0.7)
    ax.bar([p for p in x], monthly['销售额增长率'].iloc[1:], width=0.25, label='销售额增长率', color='orange', alpha=0.7)
    ax.bar([p + 0.25 for p in x], monthly['订单数增长率'].iloc[1:], width=0.25, label='订单数增长率', color='blue', alpha=0.7)
    
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('增长率 (%)', fontsize=12)
    ax.set_title('销售增长率分析 (环比)', fontsize=14, color='red')
    ax.set_xticks(x)
    ax.set_xticklabels(["{}月".format(i) for i in x], rotation=45)
    ax.legend(loc='best')
    ax.grid(alpha=0.3, axis='y')
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 峰值分析")
        
        max_gmv_month = monthly.loc[monthly['GMV'].idxmax(), 'month']
        max_gmv_value = monthly['GMV'].max()
        st.info(f"📊 GMV最高月份: {max_gmv_month}月 (¥{max_gmv_value:,.2f})")
        
        max_orders_month = monthly.loc[monthly['订单数'].idxmax(), 'month']
        max_orders_value = monthly['订单数'].max()
        st.info(f"📦 订单最多月份: {max_orders_month}月 ({max_orders_value}单)")
    
    with col2:
        st.subheader("📉 低谷分析")
        
        min_gmv_month = monthly.loc[monthly['GMV'].idxmin(), 'month']
        min_gmv_value = monthly['GMV'].min()
        st.warning(f"📊 GMV最低月份: {min_gmv_month}月 (¥{min_gmv_value:,.2f})")
        
        min_orders_month = monthly.loc[monthly['订单数'].idxmin(), 'month']
        min_orders_value = monthly['订单数'].min()
        st.warning(f"📦 订单最少月份: {min_orders_month}月 ({min_orders_value}单)")
