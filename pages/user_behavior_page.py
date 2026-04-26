import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import get_weekday_distribution, get_hourly_distribution

def render_user_behavior_page(df):
    st.title("👤 用户行为分析")
    st.markdown("---")
    
    weekday = get_weekday_distribution(df)
    hourly = get_hourly_distribution(df)
    
    st.subheader("📅 每周订单量分布")
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc', '#c2c2f0', '#ffb3e6']
    bars = ax.bar(weekday['星期'], weekday['订单数'], color=colors, alpha=0.7, width=0.6)
    
    ax.set_xlabel('星期', fontsize=12)
    ax.set_ylabel('订单数', fontsize=12)
    ax.set_title('每周各天订单量分布', fontsize=14, color='red')
    ax.grid(alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{height}',
               ha='center', va='bottom', fontsize=11)
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("🕐 各时段订单量分布")
    
    fig, ax = plt.subplots(figsize=(16, 8))
    
    hourly = hourly.sort_values('时间段')
    colors = ['orange' if h >= 8 and h < 22 else 'lightgray' for h in range(len(hourly))]
    bars = ax.bar(hourly['时间段'], hourly['订单数'], color=colors, alpha=0.7, width=0.6)
    
    ax.set_xlabel('时间段', fontsize=12)
    ax.set_ylabel('订单数', fontsize=12)
    ax.set_title('各时段订单量分布', fontsize=14, color='red')
    ax.tick_params(axis='x', rotation=90)
    ax.grid(alpha=0.3, axis='y')
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{int(height)}',
               ha='center', va='bottom', fontsize=8)
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 周度分析")
        
        max_weekday = weekday.loc[weekday['订单数'].idxmax(), '星期']
        max_weekday_value = weekday['订单数'].max()
        min_weekday = weekday.loc[weekday['订单数'].idxmin(), '星期']
        min_weekday_value = weekday['订单数'].min()
        
        st.success(f"🏆 订单最多的日期: {max_weekday} ({max_weekday_value}单)")
        st.warning(f"📉 订单最少的日期: {min_weekday} ({min_weekday_value}单)")
        
        weekday_ratio = max_weekday_value / min_weekday_value
        st.info(f"📊 峰谷比: {weekday_ratio:.2f}倍")
        
        weekday_display = weekday.copy()
        weekday_display['占比'] = weekday_display['订单数'] / weekday_display['订单数'].sum()
        weekday_display['占比'] = weekday_display['占比'].apply(lambda x: f"{x:.2%}")
        weekday_display = weekday_display[['星期', '订单数', '占比']]
        weekday_display = weekday_display.reset_index(drop=True)
        weekday_display.index += 1
        
        st.dataframe(weekday_display)
    
    with col2:
        st.subheader("📊 时段分析")
        
        max_hour = hourly.loc[hourly['订单数'].idxmax(), '时间段']
        max_hour_value = hourly['订单数'].max()
        min_hour = hourly.loc[hourly['订单数'].idxmin(), '时间段']
        min_hour_value = hourly['订单数'].min()
        
        st.success(f"🏆 订单高峰时段: {max_hour} ({max_hour_value}单)")
        st.warning(f"📉 订单低谷时段: {min_hour} ({min_hour_value}单)")
        
        hourly_ratio = max_hour_value / max(min_hour_value, 1)
        st.info(f"📊 峰谷比: {hourly_ratio:.2f}倍")
        
        top_hours = hourly.nlargest(5, '订单数')
        st.markdown("**📈 Top 5 热门时段:**")
        for idx, row in top_hours.iterrows():
            st.write(f"• {row['时间段']}: {row['订单数']}单")
    
    st.markdown("---")
    
    st.subheader("📊 客单价分析")
    
    df['hour'] = df['orderTime'].dt.hour
    
    hourly_value = df.groupby('hour').agg({
        'orderAmount': ['mean', 'sum'],
        'orderID': 'count'
    }).reset_index()
    
    hourly_value.columns = ['小时', '平均订单金额', '总GMV', '订单数']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    colors1 = plt.cm.Blues(hourly_value['平均订单金额'] / hourly_value['平均订单金额'].max())
    ax1.bar(hourly_value['小时'], hourly_value['平均订单金额'], color=colors1, alpha=0.7)
    ax1.set_xlabel('小时', fontsize=12)
    ax1.set_ylabel('平均订单金额 (元)', fontsize=12)
    ax1.set_title('各时段平均订单金额', fontsize=14, color='red')
    ax1.set_xticks(range(24))
    ax1.grid(alpha=0.3, axis='y')
    
    colors2 = plt.cm.Greens(hourly_value['总GMV'] / hourly_value['总GMV'].max())
    ax2.bar(hourly_value['小时'], hourly_value['总GMV']/1000, color=colors2, alpha=0.7)
    ax2.set_xlabel('小时', fontsize=12)
    ax2.set_ylabel('总GMV (千元)', fontsize=12)
    ax2.set_title('各时段总GMV', fontsize=14, color='red')
    ax2.set_xticks(range(24))
    ax2.grid(alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("💡 运营建议")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📅 周度运营建议:**")
        
        if max_weekday in ['周六', '周日']:
            st.info("✅ 周末是订单高峰期，建议：")
            st.write("• 周末加大营销推广力度")
            st.write("• 准备充足的客服和物流支持")
        else:
            st.info(f"✅ {max_weekday}是订单高峰期，建议：")
            st.write("• 该时段重点维护服务器性能")
            st.write("• 安排更多客服值班")
        
        st.info(f"📉 {min_weekday}订单较少，建议：")
        st.write("• 推出工作日专属优惠活动")
        st.write("• 发送个性化推荐邮件/短信")
    
    with col2:
        st.markdown("**🕐 时段运营建议:**")
        
        peak_hour_num = int(max_hour.split(':')[0])
        if 9 <= peak_hour_num <= 12:
            st.info("✅ 上午是订单高峰期，建议：")
            st.write("• 上午时段推出限时秒杀活动")
            st.write("• 安排早班客服重点跟进")
        elif 14 <= peak_hour_num <= 18:
            st.info("✅ 下午是订单高峰期，建议：")
            st.write("• 下午时段推送商品推荐")
            st.write("• 确保物流及时发货")
        elif 19 <= peak_hour_num <= 22:
            st.info("✅ 晚间是订单高峰期，建议：")
            st.write("• 晚间时段加大广告投放")
            st.write("• 安排晚班客服值班")
        else:
            st.info("✅ 凌晨时段订单较少，建议：")
            st.write("• 可推出凌晨专属优惠")
            st.write("• 安排系统维护在此时段")
