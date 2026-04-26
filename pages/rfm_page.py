import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import calculate_rfm

def render_rfm_page(df):
    st.title("💎 RFM模型分析")
    st.markdown("---")
    
    rfmdf = calculate_rfm(df)
    
    if rfmdf.empty:
        st.warning("没有足够的数据进行RFM分析（可能所有订单都被退单）")
        return
    
    st.subheader("📊 RFM模型说明")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("""
        **R (Recency) - 最近消费时间**
        - 表示用户最近一次购买距离现在的天数
        - R值越小，用户越活跃
        """)
    
    with col2:
        st.info("""
        **F (Frequency) - 消费频率**
        - 表示用户在统计周期内的购买次数
        - F值越大，用户粘性越高
        """)
    
    with col3:
        st.info("""
        **M (Monetary) - 消费金额**
        - 表示用户在统计周期内的消费总金额
        - M值越大，用户价值越高
        """)
    
    st.markdown("---")
    
    st.subheader("📈 RFM统计概览")
    
    rfm_stats = rfmdf[['R', 'F', 'M']].describe()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="📅 平均R值 (天数)",
            value=f"{rfm_stats.loc['mean', 'R']:.1f}",
        )
        st.metric(
            label="📅 R值中位数",
            value=f"{rfm_stats.loc['50%', 'R']:.1f}",
        )
    
    with col2:
        st.metric(
            label="🔄 平均F值 (次数)",
            value=f"{rfm_stats.loc['mean', 'F']:.2f}",
        )
        st.metric(
            label="🔄 F值最大值",
            value=f"{rfm_stats.loc['max', 'F']:.0f}",
        )
    
    with col3:
        st.metric(
            label="💰 平均M值 (元)",
            value=f"¥{rfm_stats.loc['mean', 'M']:,.2f}",
        )
        st.metric(
            label="💰 M值最大值",
            value=f"¥{rfm_stats.loc['max', 'M']:,.2f}",
        )
    
    st.markdown("---")
    
    st.subheader("📊 用户分类分布")
    
    label_counts = rfmdf['label'].value_counts().reset_index()
    label_counts.columns = ['用户类型', '用户数']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    colors = plt.cm.Set2(range(len(label_counts)))
    
    bars = ax1.bar(label_counts['用户类型'], label_counts['用户数'], color=colors, alpha=0.7)
    ax1.set_xlabel('用户类型', fontsize=12)
    ax1.set_ylabel('用户数', fontsize=12)
    ax1.set_title('各类型用户数量分布', fontsize=14, color='red')
    ax1.tick_params(axis='x', rotation=45)
    ax1.grid(alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom')
    
    wedges, texts, autotexts = ax2.pie(
        label_counts['用户数'],
        labels=label_counts['用户类型'],
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        textprops={'fontsize': 9}
    )
    ax2.set_title('各类型用户占比', fontsize=14, color='red')
    ax2.axis('equal')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📋 用户分类明细")
    
    label_summary = rfmdf.groupby('label').agg({
        'R': ['mean', 'median'],
        'F': ['mean', 'median'],
        'M': ['mean', 'median', 'sum']
    }).round(2)
    
    label_summary.columns = ['R_均值', 'R_中位数', 'F_均值', 'F_中位数', 'M_均值', 'M_中位数', 'M_总和']
    label_summary['用户数'] = rfmdf.groupby('label').size()
    label_summary['占比'] = label_summary['用户数'] / label_summary['用户数'].sum()
    
    label_display = label_summary.copy()
    label_display['占比'] = label_display['占比'].apply(lambda x: f"{x:.2%}")
    label_display['M_均值'] = label_display['M_均值'].apply(lambda x: f"¥{x:,.2f}")
    label_display['M_中位数'] = label_display['M_中位数'].apply(lambda x: f"¥{x:,.2f}")
    label_display['M_总和'] = label_display['M_总和'].apply(lambda x: f"¥{x:,.2f}")
    
    st.dataframe(label_display)
    
    st.markdown("---")
    
    st.subheader("💡 用户分类运营策略")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**🏆 高价值用户:**")
        
        if '重要价值客户' in label_counts['用户类型'].values:
            important_value = label_counts[label_counts['用户类型'] == '重要价值客户']['用户数'].iloc[0]
            st.success(f"重要价值客户: {important_value} 人")
            st.info("""
            运营策略:
            • 提供专属VIP服务
            • 优先体验新产品
            • 个性化推荐高价值商品
            """)
        
        if '重要深耕客户' in label_counts['用户类型'].values:
            important_deep = label_counts[label_counts['用户类型'] == '重要深耕客户']['用户数'].iloc[0]
            st.info(f"重要深耕客户: {important_deep} 人")
            st.info("""
            运营策略:
            • 增加购买频率激励
            • 推出会员体系
            • 个性化推荐
            """)
        
        if '潜力客户' in label_counts['用户类型'].values:
            potential = label_counts[label_counts['用户类型'] == '潜力客户']['用户数'].iloc[0]
            st.info(f"潜力客户: {potential} 人")
            st.info("""
            运营策略:
            • 推荐高价值商品
            • 提供组合购买优惠
            • 提高客单价提升策略
            """)
    
    with col2:
        st.markdown("**⚠️ 需要关注的用户:**")
        
        if '重要唤回客户' in label_counts['用户类型'].values:
            important_recall = label_counts[label_counts['用户类型'] == '重要唤回客户']['用户数'].iloc[0]
            st.warning(f"重要唤回客户: {important_recall} 人")
            st.info("""
            运营策略:
            • 发送专属召回邮件
            • 提供回归专属优惠
            • 关注流失原因分析
            """)
        
        if '重要挽留客户' in label_counts['用户类型'].values:
            important_retain = label_counts[label_counts['用户类型'] == '重要挽留客户']['用户数'].iloc[0]
            st.warning(f"重要挽留客户: {important_retain} 人")
            st.info("""
            运营策略:
            • 限时优惠刺激
            • 个性化推送
            • 增加互动触点
            """)
        
        if '流失客户' in label_counts['用户类型'].values:
            churn = label_counts[label_counts['用户类型'] == '流失客户']['用户数'].iloc[0]
            st.error(f"流失客户: {churn} 人")
            st.info("""
            运营策略:
            • 分析流失原因
            • 尝试低成本召回
            • 优化用户调研
            """)
    
    st.markdown("---")
    
    st.subheader("📊 RFM三维分布散点图")
    
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5))
    
    colors_map = {
        '重要价值客户': 'red',
        '重要唤回客户': 'orange',
        '重要深耕客户': 'green',
        '重要挽留客户': 'yellow',
        '潜力客户': 'blue',
        '一般维持客户': 'purple',
        '新客户': 'cyan',
        '流失客户': 'gray'
    }
    
    for label in rfmdf['label'].unique():
        subset = rfmdf[rfmdf['label'] == label]
        ax1.scatter(subset['R'], subset['F'], label=label, 
                    color=colors_map.get(label, 'gray'), alpha=0.6, s=30)
    
    ax1.set_xlabel('R (最近消费天数)', fontsize=11)
    ax1.set_ylabel('F (消费频率)', fontsize=11)
    ax1.set_title('R vs F 分布', fontsize=14, color='red')
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(alpha=0.3)
    
    for label in rfmdf['label'].unique():
        subset = rfmdf[rfmdf['label'] == label]
        ax2.scatter(subset['R'], subset['M'], label=label, 
                    color=colors_map.get(label, 'gray'), alpha=0.6, s=30)
    
    ax2.set_xlabel('R (最近消费天数)', fontsize=11)
    ax2.set_ylabel('M (消费金额)', fontsize=11)
    ax2.set_title('R vs M 分布', fontsize=14, color='red')
    ax2.grid(alpha=0.3)
    
    for label in rfmdf['label'].unique():
        subset = rfmdf[rfmdf['label'] == label]
        ax3.scatter(subset['F'], subset['M'], label=label, 
                    color=colors_map.get(label, 'gray'), alpha=0.6, s=30)
    
    ax3.set_xlabel('F (消费频率)', fontsize=11)
    ax3.set_ylabel('M (消费金额)', fontsize=11)
    ax3.set_title('F vs M 分布', fontsize=14, color='red')
    ax3.grid(alpha=0.3)
    
    plt.tight_layout()
    st.pyplot(fig)
