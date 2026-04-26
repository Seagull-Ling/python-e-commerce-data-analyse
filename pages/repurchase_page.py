import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from data_loader import calculate_repurchase_rate

def render_repurchase_page(df):
    st.title("🔄 复购率分析")
    st.markdown("---")
    
    st.subheader("📖 复购率定义说明")
    
    st.info("""
    **复购率**: 在某时间窗口内消费两次及以上的用户在总消费用户中占比。
    
    计算公式:
    - 复购率 = 消费2次及以上用户数 ÷ 总消费用户数 × 100%
    
    **本分析采用月度时间窗口**，即统计每个月的用户复购情况。
    """)
    
    st.markdown("---")
    
    repurchase_rate, pivoted_counts = calculate_repurchase_rate(df)
    
    if repurchase_rate.empty:
        st.warning("数据不足，无法计算复购率")
        return
    
    st.subheader("📈 月度复购率趋势")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = repurchase_rate['month']
    x_ticks_label = ["{}月".format(i) for i in x]
    
    ax.plot(x, repurchase_rate['复购率'] * 100, label='复购率', 
            color="red", marker='o', linewidth=2)
    
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('复购率 (%)', fontsize=12)
    ax.set_title('各月度复购率趋势', fontsize=14, color='red')
    ax.set_xticks(x)
    ax.set_xticklabels(x_ticks_label, rotation=45)
    ax.legend(loc='best')
    ax.grid(alpha=0.3)
    ax.set_ylim(bottom=0)
    
    for a, b in zip(x, repurchase_rate['复购率'] * 100):
        ax.annotate(f'{b:.2f}%', xy=(a, b), xytext=(-10, 10), 
                   textcoords='offset points', fontsize=10)
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📊 用户消费频次分析")
    
    user_order_counts = pivoted_counts.sum(axis=1).reset_index()
    user_order_counts.columns = ['userID', '总订单数']
    
    order_count_stats = user_order_counts['总订单数'].value_counts().sort_index()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    order_count_labels = []
    order_count_values = []
    
    for count in range(1, int(order_count_stats.index.max()) + 1):
        if count in order_count_stats.index:
            order_count_labels.append(f'{count}次')
            order_count_values.append(order_count_stats[count])
        else:
            order_count_labels.append(f'{count}次')
            order_count_values.append(0)
    
    colors = ['green' if i == 0 else 'orange' if i == 1 else 'red' for i in range(len(order_count_labels))]
    bars1 = ax1.bar(order_count_labels, order_count_values, color=colors, alpha=0.7)
    ax1.set_xlabel('消费次数', fontsize=12)
    ax1.set_ylabel('用户数', fontsize=12)
    ax1.set_title('用户消费频次分布', fontsize=14, color='red')
    ax1.grid(alpha=0.3, axis='y')
    
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom')
    
    total_users = len(user_order_counts)
    one_time_users = len(user_order_counts[user_order_counts['总订单数'] == 1])
    repeat_users = total_users - one_time_users
    
    pie_labels = ['仅消费1次', '复购用户 (≥2次)']
    pie_values = [one_time_users, repeat_users]
    pie_colors = ['#ff9999', '#66b3ff']
    
    wedges, texts, autotexts = ax2.pie(
        pie_values,
        labels=pie_labels,
        autopct='%1.1f%%',
        startangle=90,
        colors=pie_colors,
        textprops={'fontsize': 11}
    )
    ax2.set_title('复购用户 vs 单次消费用户', fontsize=14, color='red')
    ax2.axis('equal')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📋 复购率数据明细")
    
    col1, col2 = st.columns(2)
    
    with col1:
        repurchase_display = repurchase_rate.copy()
        repurchase_display['复购率'] = repurchase_display['复购率'].apply(lambda x: f"{x:.2%}")
        repurchase_display.columns = ['月份', '复购率']
        repurchase_display = repurchase_display.reset_index(drop=True)
        repurchase_display.index += 1
        
        st.dataframe(repurchase_display)
    
    with col2:
        st.markdown("**📊 关键指标汇总:**")
        
        avg_repurchase_rate = repurchase_rate['复购率'].mean()
        max_repurchase_rate = repurchase_rate['复购率'].max()
        min_repurchase_rate = repurchase_rate['复购率'].min()
        
        st.metric(
            label="📈 平均复购率",
            value=f"{avg_repurchase_rate:.2%}",
        )
        
        max_month = repurchase_rate.loc[repurchase_rate['复购率'].idxmax(), 'month']
        st.metric(
            label=f"🏆 最高复购率 ({max_month}月)",
            value=f"{max_repurchase_rate:.2%}",
        )
        
        min_month = repurchase_rate.loc[repurchase_rate['复购率'].idxmin(), 'month']
        st.metric(
            label=f"📉 最低复购率 ({min_month}月)",
            value=f"{min_repurchase_rate:.2%}",
        )
    
    st.markdown("---")
    
    st.subheader("📊 高价值复购用户分析")
    
    repeat_users_df = user_order_counts[user_order_counts['总订单数'] >= 2]
    
    if not repeat_users_df.empty:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="🔄 复购用户数",
                value=f"{len(repeat_users_df)}",
                delta=f"占比 {len(repeat_users_df)/total_users:.2%}"
            )
        
        with col2:
            max_orders = repeat_users_df['总订单数'].max()
            st.metric(
                label="🏆 最高购买次数",
                value=f"{max_orders} 次",
            )
        
        with col3:
            avg_orders_repeat = repeat_users_df['总订单数'].mean()
            st.metric(
                label="📊 复购用户平均购买次数",
                value=f"{avg_orders_repeat:.2f} 次",
            )
        
        st.markdown("---")
        
        st.subheader("💡 提升复购率的策略建议")
        
        if avg_repurchase_rate < 0.1:
            st.error("⚠️ 复购率较低，需要重点关注用户留存！")
            st.markdown("""
            **建议策略:**
            1. **建立会员体系**: 积分、等级、专属优惠
            2. **个性化推荐**: 基于购买历史推荐相关商品
            3. **定期回访**: 邮件、短信提醒新品和优惠
            4. **复购优惠**: 第二次购买享受折扣
            5. **订阅服务**: 定期配送常用商品
            """)
        elif avg_repurchase_rate < 0.2:
            st.warning("⚠️ 复购率一般，有提升空间。")
            st.markdown("""
            **建议策略:**
            1. **优化会员权益**: 提升复购用户的感知价值
            2. **精准营销**: 对潜在复购用户定向推送
            3. **售后跟进**: 购买后主动回访提升满意度
            4. **限时优惠**: 设置购买后一定时间内的复购优惠
            """)
        else:
            st.success("✅ 复购率表现良好，用户粘性较高。")
            st.markdown("""
            **建议策略:**
            1. **维持现有策略**: 保持良好的用户体验
            2. **精细化运营**: 对高价值用户提供更多增值服务
            3. **口碑传播**: 鼓励老用户推荐新用户
            4. **产品升级**: 根据用户反馈持续优化产品
            """)
    else:
        st.warning("数据中没有复购用户（所有用户都只购买了一次）")
