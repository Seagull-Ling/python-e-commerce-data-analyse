import streamlit as st
import matplotlib.pyplot as plt
from data_loader import get_channel_distribution, get_platform_distribution

def render_channel_page(df):
    st.title("🌐 渠道来源分析")
    st.markdown("---")
    
    channel = get_channel_distribution(df)
    platform = get_platform_distribution(df)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 各渠道来源用户占比")
        
        fig, ax = plt.subplots(figsize=(8, 8))
        
        colors = plt.cm.Set3(range(len(channel)))
        wedges, texts, autotexts = ax.pie(
            channel['用户数'],
            labels=channel['渠道'],
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            textprops={'fontsize': 10}
        )
        
        ax.set_title('各渠道来源用户占比', fontsize=14, color='red')
        ax.axis('equal')
        
        st.pyplot(fig)
    
    with col2:
        st.subheader("📋 渠道数据明细")
        
        channel_display = channel.copy()
        channel_display['占比'] = channel_display['用户数'] / channel_display['用户数'].sum()
        channel_display['占比'] = channel_display['占比'].apply(lambda x: f"{x:.2%}")
        channel_display = channel_display.reset_index(drop=True)
        channel_display.index += 1
        
        st.dataframe(channel_display)
        
        top_channel = channel.iloc[0]['渠道']
        top_channel_count = channel.iloc[0]['用户数']
        top_channel_pct = top_channel_count / channel['用户数'].sum()
        
        st.success(f"🏆 主要流量渠道: {top_channel}，占比 {top_channel_pct:.2%}")
    
    st.markdown("---")
    
    st.subheader("📊 平台类型分布")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = plt.cm.Paired(range(len(platform)))
        bars = ax.bar(platform['平台'], platform['用户数'], color=colors, alpha=0.7)
        
        ax.set_xlabel('平台类型', fontsize=12)
        ax.set_ylabel('用户数', fontsize=12)
        ax.set_title('各平台用户分布', fontsize=14, color='red')
        ax.grid(alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:,}',
                   ha='center', va='bottom')
        
        st.pyplot(fig)
    
    with col2:
        platform_display = platform.copy()
        platform_display['占比'] = platform_display['用户数'] / platform_display['用户数'].sum()
        platform_display['占比'] = platform_display['占比'].apply(lambda x: f"{x:.2%}")
        platform_display = platform_display.reset_index(drop=True)
        platform_display.index += 1
        
        st.dataframe(platform_display)
        
        st.markdown("### 📈 平台分析")
        
        platform_map = {
            'WechatMP': '微信小程序',
            'APP': '独立APP',
            'ALiMP': '阿里系小程序',
            'WEB': '网页端'
        }
        
        for idx, row in platform.iterrows():
            platform_name = platform_map.get(row['平台'], row['平台'])
            pct = row['用户数'] / platform['用户数'].sum()
            if idx == 0:
                st.success(f"🥇 {platform_name}: {row['用户数']} 用户 ({pct:.2%})")
            elif idx == 1:
                st.info(f"🥈 {platform_name}: {row['用户数']} 用户 ({pct:.2%})")
            elif idx == 2:
                st.warning(f"🥉 {platform_name}: {row['用户数']} 用户 ({pct:.2%})")
            else:
                st.write(f"📊 {platform_name}: {row['用户数']} 用户 ({pct:.2%})")
    
    st.markdown("---")
    
    st.subheader("📊 渠道-平台交叉分析")
    
    cross_analysis = df.groupby(['chanelID', 'platformType']).agg({
        'userID': 'count',
        'orderAmount': 'sum'
    }).reset_index()
    
    cross_analysis.columns = ['渠道', '平台', '用户数', 'GMV']
    cross_analysis = cross_analysis.sort_values('GMV', ascending=False)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    channels = cross_analysis['渠道'].unique()
    platforms = cross_analysis['平台'].unique()
    
    colors = plt.cm.tab10(range(len(platforms)))
    
    for i, platform in enumerate(platforms):
        platform_data = cross_analysis[cross_analysis['平台'] == platform]
        x_positions = [list(channels).index(c) for c in platform_data['渠道']]
        ax.bar([p + i * 0.2 for p in x_positions], platform_data['GMV']/10000, 
               width=0.2, label=platform, color=colors[i], alpha=0.7)
    
    ax.set_xlabel('渠道', fontsize=12)
    ax.set_ylabel('GMV (万元)', fontsize=12)
    ax.set_title('各渠道-平台GMV分布', fontsize=14, color='red')
    ax.set_xticks([p + 0.2*(len(platforms)-1)/2 for p in range(len(channels))])
    ax.set_xticklabels(channels, rotation=45, ha='right')
    ax.legend(title='平台')
    ax.grid(alpha=0.3, axis='y')
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("💡 渠道分析洞察")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        top_channel_gmv = cross_analysis.groupby('渠道')['GMV'].sum().idxmax()
        top_channel_gmv_value = cross_analysis.groupby('渠道')['GMV'].sum().max()
        st.metric(
            label="🏆 最佳渠道",
            value=top_channel_gmv,
            delta=f"¥{top_channel_gmv_value:,.0f}"
        )
    
    with col2:
        top_platform_gmv = cross_analysis.groupby('平台')['GMV'].sum().idxmax()
        top_platform_gmv_value = cross_analysis.groupby('平台')['GMV'].sum().max()
        st.metric(
            label="🏆 最佳平台",
            value=top_platform_gmv,
            delta=f"¥{top_platform_gmv_value:,.0f}"
        )
    
    with col3:
        total_users = channel['用户数'].sum()
        avg_per_channel = total_users / len(channel)
        st.metric(
            label="📊 平均每渠道用户",
            value=f"{avg_per_channel:.0f}",
            delta=f"共{len(channel)}个渠道"
        )
