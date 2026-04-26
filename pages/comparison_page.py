import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from data_loader import filter_by_date, get_overview_stats

def render_comparison_page(df):
    st.title("📉 时间对比分析")
    st.markdown("---")
    
    df['orderDate'] = df['orderTime'].dt.date
    min_date = df['orderDate'].min()
    max_date = df['orderDate'].max()
    
    st.subheader("📅 选择对比时间段")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 时间段 A:**")
        period_a_type = st.radio(
            "选择方式",
            ["自定义", "本月", "上月", "今年", "去年同期"],
            key="period_a",
            horizontal=True
        )
        
        if period_a_type == "自定义":
            a_start = st.date_input("开始日期", min_date, key="a_start")
            a_end = st.date_input("结束日期", max_date, key="a_end")
        else:
            today = max_date
            if period_a_type == "本月":
                a_start = today.replace(day=1)
                a_end = today
            elif period_a_type == "上月":
                if today.month == 1:
                    a_start = today.replace(year=today.year-1, month=12, day=1)
                    a_end = today.replace(year=today.year-1, month=12, day=31)
                else:
                    a_start = today.replace(month=today.month-1, day=1)
                    if today.month == 1:
                        a_end = today.replace(year=today.year-1, month=12, day=31)
                    else:
                        a_end = today.replace(month=today.month, day=1) - pd.Timedelta(days=1)
            elif period_a_type == "今年":
                a_start = today.replace(month=1, day=1)
                a_end = today
            else:
                a_start = today.replace(year=today.year-1, month=1, day=1)
                a_end = today.replace(year=today.year-1, month=today.month, day=today.day)
            
            st.info(f"时间段 A: {a_start} ~ {a_end}")
    
    with col2:
        st.markdown("**📊 时间段 B:**")
        period_b_type = st.radio(
            "选择方式",
            ["自定义", "本月", "上月", "今年", "去年同期"],
            key="period_b",
            horizontal=True
        )
        
        if period_b_type == "自定义":
            b_start = st.date_input("开始日期", min_date, key="b_start")
            b_end = st.date_input("结束日期", max_date, key="b_end")
        else:
            today = max_date
            if period_b_type == "本月":
                b_start = today.replace(day=1)
                b_end = today
            elif period_b_type == "上月":
                if today.month == 1:
                    b_start = today.replace(year=today.year-1, month=12, day=1)
                    b_end = today.replace(year=today.year-1, month=12, day=31)
                else:
                    b_start = today.replace(month=today.month-1, day=1)
                    if today.month == 1:
                        b_end = today.replace(year=today.year-1, month=12, day=31)
                    else:
                        b_end = today.replace(month=today.month, day=1) - pd.Timedelta(days=1)
            elif period_b_type == "今年":
                b_start = today.replace(month=1, day=1)
                b_end = today
            else:
                b_start = today.replace(year=today.year-1, month=1, day=1)
                b_end = today.replace(year=today.year-1, month=today.month, day=today.day)
            
            st.info(f"时间段 B: {b_start} ~ {b_end}")
    
    if st.button("开始对比分析", type="primary"):
        df_a = filter_by_date(df, a_start, a_end)
        df_b = filter_by_date(df, b_start, b_end)
        
        if df_a.empty:
            st.warning(f"时间段 A ({a_start} ~ {a_end}) 没有数据")
            return
        if df_b.empty:
            st.warning(f"时间段 B ({b_start} ~ {b_end}) 没有数据")
            return
        
        stats_a = get_overview_stats(df_a)
        stats_b = get_overview_stats(df_b)
        
        st.markdown("---")
        st.subheader("📊 核心指标对比")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            gmv_change = (stats_b['gmv'] - stats_a['gmv']) / stats_a['gmv'] * 100 if stats_a['gmv'] > 0 else 0
            st.metric(
                label="💰 销售GMV",
                value=f"¥{stats_b['gmv']:,.2f}",
                delta=f"{gmv_change:+.2f}%",
            )
            st.caption(f"对比时间段: ¥{stats_a['gmv']:,.2f}")
        
        with col2:
            order_change = (stats_b['order_count'] - stats_a['order_count']) / stats_a['order_count'] * 100 if stats_a['order_count'] > 0 else 0
            st.metric(
                label="📦 订单总数",
                value=f"{stats_b['order_count']:,}",
                delta=f"{order_change:+.2f}%",
            )
            st.caption(f"对比时间段: {stats_a['order_count']:,}")
        
        with col3:
            aov_change = (stats_b['avg_order_value'] - stats_a['avg_order_value']) / stats_a['avg_order_value'] * 100 if stats_a['avg_order_value'] > 0 else 0
            st.metric(
                label="🛒 客单价",
                value=f"¥{stats_b['avg_order_value']:,.2f}",
                delta=f"{aov_change:+.2f}%",
            )
            st.caption(f"对比时间段: ¥{stats_a['avg_order_value']:,.2f}")
        
        with col4:
            chargeback_change = (stats_b['chargeback_rate'] - stats_a['chargeback_rate']) * 100
            st.metric(
                label="⚠️ 退单率",
                value=f"{stats_b['chargeback_rate']:.2%}",
                delta=f"{chargeback_change:+.2f} 个百分点",
            )
            st.caption(f"对比时间段: {stats_a['chargeback_rate']:.2%}")
        
        st.markdown("---")
        
        st.subheader("📈 详细指标对比表")
        
        comparison_data = {
            '指标': [
                '销售GMV',
                '实际销售额',
                '订单总数',
                '用户总数',
                '平均订单金额',
                '平均支付金额',
                '平均折扣率',
                '退单数量',
                '退单率'
            ],
            f'时间段 A ({a_start} ~ {a_end})': [
                f"¥{stats_a['gmv']:,.2f}",
                f"¥{stats_a['actual_sales']:,.2f}",
                f"{stats_a['order_count']:,}",
                f"{stats_a['user_count']:,}",
                f"¥{stats_a['avg_order_value']:,.2f}",
                f"¥{stats_a['avg_payment']:,.2f}",
                f"{stats_a['avg_discount']:.1%}",
                f"{stats_a['chargeback_count']:,}",
                f"{stats_a['chargeback_rate']:.2%}"
            ],
            f'时间段 B ({b_start} ~ {b_end})': [
                f"¥{stats_b['gmv']:,.2f}",
                f"¥{stats_b['actual_sales']:,.2f}",
                f"{stats_b['order_count']:,}",
                f"{stats_b['user_count']:,}",
                f"¥{stats_b['avg_order_value']:,.2f}",
                f"¥{stats_b['avg_payment']:,.2f}",
                f"{stats_b['avg_discount']:.1%}",
                f"{stats_b['chargeback_count']:,}",
                f"{stats_b['chargeback_rate']:.2%}"
            ],
            '变化率': [
                f"{gmv_change:+.2f}%",
                f"{(stats_b['actual_sales'] - stats_a['actual_sales']) / stats_a['actual_sales'] * 100 if stats_a['actual_sales'] > 0 else 0:+.2f}%",
                f"{order_change:+.2f}%",
                f"{(stats_b['user_count'] - stats_a['user_count']) / stats_a['user_count'] * 100 if stats_a['user_count'] > 0 else 0:+.2f}%",
                f"{aov_change:+.2f}%",
                f"{(stats_b['avg_payment'] - stats_a['avg_payment']) / stats_a['avg_payment'] * 100 if stats_a['avg_payment'] > 0 else 0:+.2f}%",
                f"{(stats_b['avg_discount'] - stats_a['avg_discount']) / stats_a['avg_discount'] * 100 if stats_a['avg_discount'] > 0 else 0:+.2f}%",
                f"{(stats_b['chargeback_count'] - stats_a['chargeback_count']) / stats_a['chargeback_count'] * 100 if stats_a['chargeback_count'] > 0 else 0:+.2f}%",
                f"{chargeback_change:+.2f} 百分点"
            ]
        }
        
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df = comparison_df.set_index('指标')
        st.dataframe(comparison_df)
        
        st.markdown("---")
        
        st.subheader("📊 可视化对比图表")
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        metrics = ['GMV (万元)', '订单数', '客单价 (元)', '退单率 (%)']
        values_a = [
            stats_a['gmv'] / 10000,
            stats_a['order_count'],
            stats_a['avg_order_value'],
            stats_a['chargeback_rate'] * 100
        ]
        values_b = [
            stats_b['gmv'] / 10000,
            stats_b['order_count'],
            stats_b['avg_order_value'],
            stats_b['chargeback_rate'] * 100
        ]
        
        x = np.arange(len(metrics))
        width = 0.35
        
        ax1.bar(x - width/2, values_a, width, label='时间段 A', color='#66b3ff', alpha=0.7)
        ax1.bar(x + width/2, values_b, width, label='时间段 B', color='#ff9999', alpha=0.7)
        ax1.set_xlabel('指标', fontsize=11)
        ax1.set_ylabel('数值', fontsize=11)
        ax1.set_title('核心指标对比', fontsize=14, color='red')
        ax1.set_xticks(x)
        ax1.set_xticklabels(metrics)
        ax1.legend()
        ax1.grid(alpha=0.3, axis='y')
        
        for i, (va, vb) in enumerate(zip(values_a, values_b)):
            ax1.text(i - width/2, va, f'{va:.2f}', ha='center', va='bottom', fontsize=8)
            ax1.text(i + width/2, vb, f'{vb:.2f}', ha='center', va='bottom', fontsize=8)
        
        changes = [gmv_change, order_change, aov_change, chargeback_change]
        colors = ['green' if c >= 0 else 'red' for c in changes]
        
        ax2.bar(metrics, changes, color=colors, alpha=0.7)
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax2.set_xlabel('指标', fontsize=11)
        ax2.set_ylabel('变化率 (%)', fontsize=11)
        ax2.set_title('各指标变化率', fontsize=14, color='red')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(alpha=0.3, axis='y')
        
        for i, c in enumerate(changes):
            ax2.text(i, c, f'{c:+.2f}%', ha='center', va='bottom' if c >= 0 else 'top', fontsize=9)
        
        df_a['day'] = df_a['orderTime'].dt.date
        df_b['day'] = df_b['orderTime'].dt.date
        
        daily_a = df_a.groupby('day').agg({
            'orderAmount': 'sum',
            'orderID': 'count'
        }).reset_index()
        daily_a.columns = ['日期', 'GMV_A', '订单数_A']
        
        daily_b = df_b.groupby('day').agg({
            'orderAmount': 'sum',
            'orderID': 'count'
        }).reset_index()
        daily_b.columns = ['日期', 'GMV_B', '订单数_B']
        
        if len(daily_a) > 1:
            ax3.plot(range(len(daily_a)), daily_a['GMV_A'] / 1000, 
                     color='#66b3ff', marker='o', linewidth=2, label='时间段 A')
            ax3.set_xlabel('天数', fontsize=11)
            ax3.set_ylabel('GMV (千元)', fontsize=11)
            ax3.set_title('时间段 A 每日GMV趋势', fontsize=14, color='red')
            ax3.legend()
            ax3.grid(alpha=0.3)
        else:
            ax3.text(0.5, 0.5, '时间段 A 数据不足\n无法绘制趋势图', 
                    ha='center', va='center', transform=ax3.transAxes, fontsize=12)
            ax3.set_title('时间段 A 每日GMV趋势', fontsize=14, color='red')
        
        if len(daily_b) > 1:
            ax4.plot(range(len(daily_b)), daily_b['GMV_B'] / 1000, 
                     color='#ff9999', marker='s', linewidth=2, label='时间段 B')
            ax4.set_xlabel('天数', fontsize=11)
            ax4.set_ylabel('GMV (千元)', fontsize=11)
            ax4.set_title('时间段 B 每日GMV趋势', fontsize=14, color='red')
            ax4.legend()
            ax4.grid(alpha=0.3)
        else:
            ax4.text(0.5, 0.5, '时间段 B 数据不足\n无法绘制趋势图', 
                    ha='center', va='center', transform=ax4.transAxes, fontsize=12)
            ax4.set_title('时间段 B 每日GMV趋势', fontsize=14, color='red')
        
        plt.tight_layout()
        st.pyplot(fig)
        
        st.markdown("---")
        
        st.subheader("💡 对比分析洞察")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📈 增长分析:**")
            
            if gmv_change > 0:
                st.success(f"✅ GMV 增长 {gmv_change:+.2f}%，表现良好")
            else:
                st.error(f"⚠️ GMV 下降 {gmv_change:+.2f}%，需要关注")
            
            if order_change > 0:
                st.success(f"✅ 订单数 增长 {order_change:+.2f}%")
            else:
                st.warning(f"⚠️ 订单数 下降 {order_change:+.2f}%")
        
        with col2:
            st.markdown("**📊 质量分析:**")
            
            if aov_change > 0:
                st.success(f"✅ 客单价 提升 {aov_change:+.2f}%")
            else:
                st.info(f"📉 客单价 下降 {aov_change:+.2f}%")
            
            if chargeback_change > 0:
                st.error(f"⚠️ 退单率 上升 {chargeback_change:+.2f} 个百分点")
            else:
                st.success(f"✅ 退单率 下降 {chargeback_change:+.2f} 个百分点")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("**时间段 A 数据概览:**")
            st.write(f"- 时间范围: {a_start} ~ {a_end}")
            st.write(f"- 数据量: {len(df_a)} 条订单")
            st.write(f"- 覆盖用户: {stats_a['user_count']} 人")
            st.write(f"- 平均日订单: {len(df_a) / max((a_end - a_start).days + 1, 1):.1f} 单")
        
        with col2:
            st.info("**时间段 B 数据概览:**")
            st.write(f"- 时间范围: {b_start} ~ {b_end}")
            st.write(f"- 数据量: {len(df_b)} 条订单")
            st.write(f"- 覆盖用户: {stats_b['user_count']} 人")
            st.write(f"- 平均日订单: {len(df_b) / max((b_end - b_start).days + 1, 1):.1f} 单")
