import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from datetime import datetime, timedelta
import os

matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False

st.set_page_config(page_title="电商数据分析系统", layout="wide", page_icon="📊")

@st.cache(allow_output_mutation=True)
def load_and_clean_data(file_path):
    df = pd.read_excel(file_path, index_col='id')
    
    startTime = datetime(2020, 1, 1)
    endTime = datetime(2020, 12, 31, 23, 59, 59)
    
    df['orderTime'] = pd.to_datetime(df['orderTime'])
    df['payTime'] = pd.to_datetime(df['payTime'])
    
    df = df[(df.orderTime >= startTime) & (df.orderTime <= endTime)]
    
    df['payinterval'] = (df.payTime - df.orderTime).dt.total_seconds()
    df = df[(df.payinterval <= 1800) & (df.payinterval >= 0)]
    
    df = df[(df.orderAmount >= 0) & (df.payment >= 0)]
    
    df = df.drop_duplicates(subset=['orderID'], keep='first')
    
    df = df[df.goodsID != 'PR000000']
    
    if df['chanelID'].isnull().any():
        df['chanelID'] = df['chanelID'].fillna(df['chanelID'].mode()[0])
    
    df['platformType'] = df['platformType'].str.replace(" ", "")
    
    df['discount'] = (df.payment / df.orderAmount)
    meanDiscount = df[df['discount'] <= 1].discount.sum() / df[df['discount'] <= 1].discount.size
    df.loc[df['discount'] > 1, 'payment'] = df.loc[df['discount'] > 1, 'orderAmount'] * meanDiscount
    df['discount'] = round((df.payment / df.orderAmount), 2)
    
    df['month'] = df['orderTime'].dt.month
    df['weekday'] = df['orderTime'].dt.dayofweek + 1
    df['orderDate'] = df['orderTime'].dt.date
    
    return df

def sidebar_data_selection():
    st.sidebar.title("📂 数据选择")
    
    data_files = {
        "数据1（双11高峰型）": "data/sample_data_1.xlsx",
        "数据2（年中促销型）": "data/sample_data_2.xlsx",
        "数据3（年末冲刺型）": "data/sample_data_3.xlsx"
    }
    
    selected_data = st.sidebar.selectbox(
        "请选择要分析的数据集",
        list(data_files.keys())
    )
    
    return data_files[selected_data], selected_data

def overview_module(df):
    st.header("📊 电商数据分析报告")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        gmv = df.orderAmount.sum() / 10000
        st.metric("销售GMV (万元)", f"{gmv:.2f}")
    
    with col2:
        total_payment = df.payment.sum() / 10000
        st.metric("成交总额 (万元)", f"{total_payment:.2f}")
    
    with col3:
        actual_payment = df[df.chargeback == "否"].payment.sum() / 10000
        st.metric("实际成交额 (万元)", f"{actual_payment:.2f}")
    
    with col4:
        order_count = df.orderID.nunique()
        st.metric("订单总数", f"{order_count:,}")
    
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        chargeback_count = df[df.chargeback == "是"].orderID.size
        st.metric("退单数量", f"{chargeback_count:,}")
    
    with col6:
        chargeback_rate = chargeback_count / order_count * 100
        st.metric("退单率", f"{chargeback_rate:.2f}%")
    
    with col7:
        user_count = df.userID.nunique()
        st.metric("用户总数", f"{user_count:,}")
    
    with col8:
        avg_order_amount = df.orderAmount.sum() / order_count
        st.metric("客单价 (元)", f"{avg_order_amount:.2f}")
    
    st.subheader("📈 核心数据趋势")
    
    monthly_data = df.groupby('month').agg({
        'orderAmount': 'sum',
        'payment': 'sum',
        'orderID': 'count'
    }).reset_index()
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    ax1 = axes[0]
    x = monthly_data['month']
    y1 = monthly_data['orderAmount'] / 10000
    y2 = monthly_data['payment'] / 10000
    y3 = df[df.chargeback == "否"].groupby('month')['payment'].sum().values / 10000
    
    ax1.plot(x, y1, label='GMV', color='red', marker='o', linewidth=2)
    ax1.plot(x, y2, label='销售额', color='orange', marker='*', linewidth=2)
    ax1.plot(x, y3, label='不含退单', color='blue', marker='.', linewidth=2)
    
    for a, b in zip(x, y1):
        ax1.annotate(f'{b:.1f}', xy=(a, b), xytext=(-10, 10), textcoords='offset points', fontsize=8)
    
    ax1.set_xlabel('月份', fontsize=12)
    ax1.set_ylabel('销售额 (万元)', fontsize=12)
    ax1.set_title('销售额走势', fontsize=14, color='red')
    ax1.legend(loc='upper left')
    ax1.grid(alpha=0.3)
    ax1.set_xticks(range(1, 13))
    ax1.set_xticklabels([f'{i}月' for i in range(1, 13)])
    
    ax2 = axes[1]
    order_counts = monthly_data['orderID']
    bars = ax2.bar(x, order_counts, color='skyblue', alpha=0.7)
    
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontsize=10)
    
    ax2.set_xlabel('月份', fontsize=12)
    ax2.set_ylabel('订单数量', fontsize=12)
    ax2.set_title('月度订单趋势', fontsize=14, color='blue')
    ax2.set_xticks(range(1, 13))
    ax2.set_xticklabels([f'{i}月' for i in range(1, 13)])
    ax2.grid(alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.subheader("📋 数据概览")
    
    data_view_option = st.radio("选择查看:", ["数据描述", "数据样本"])
    
    if data_view_option == "数据描述":
        st.dataframe(df.describe())
    else:
        st.dataframe(df.head(10))

def sales_trend_module(df):
    st.header("📈 销售趋势分析")
    
    monthly_sales = df.groupby('month').agg({
        'orderAmount': ['sum', 'count'],
        'payment': 'sum'
    }).round(2)
    
    monthly_sales.columns = ['GMV(万元)', '订单数', '实际销售额(万元)']
    monthly_sales['GMV(万元)'] = monthly_sales['GMV(万元)'] / 10000
    monthly_sales['实际销售额(万元)'] = monthly_sales['实际销售额(万元)'] / 10000
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("月度销售数据")
        st.dataframe(monthly_sales, )
    
    with col2:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = monthly_sales.index
        y1 = monthly_sales['GMV(万元)']
        y2 = monthly_sales['实际销售额(万元)']
        
        ax.plot(x, y1, label='GMV', color='red', marker='o', linewidth=2, markersize=8)
        ax.plot(x, y2, label='实际销售额', color='blue', marker='s', linewidth=2, markersize=8)
        
        for a, b in zip(x, y1):
            ax.annotate(f'{b:.1f}万', xy=(a, b), xytext=(-5, 10), textcoords='offset points', fontsize=9)
        
        ax.set_xlabel('月份', fontsize=12)
        ax.set_ylabel('金额 (万元)', fontsize=12)
        ax.set_title('销售趋势对比', fontsize=14, color='red')
        ax.legend(loc='best')
        ax.grid(alpha=0.3)
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels([f'{i}月' for i in range(1, 13)])
        
        st.pyplot(fig)
    
    st.subheader("📊 订单量与客单价分析")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    order_counts = monthly_sales['订单数']
    bars1 = ax1.bar(monthly_sales.index, order_counts, color='coral', alpha=0.7)
    
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontsize=10)
    
    ax1.set_xlabel('月份', fontsize=11)
    ax1.set_ylabel('订单数', fontsize=11)
    ax1.set_title('月度订单量分布', fontsize=13)
    ax1.set_xticks(range(1, 13))
    ax1.grid(alpha=0.3, axis='y')
    
    avg_order = monthly_sales['GMV(万元)'] * 10000 / monthly_sales['订单数']
    bars2 = ax2.bar(monthly_sales.index, avg_order, color='teal', alpha=0.7)
    
    for bar in bars2:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}元', ha='center', va='bottom', fontsize=9)
    
    ax2.set_xlabel('月份', fontsize=11)
    ax2.set_ylabel('客单价 (元)', fontsize=11)
    ax2.set_title('月度客单价变化', fontsize=13)
    ax2.set_xticks(range(1, 13))
    ax2.grid(alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.subheader("⚠️ 退单分析")
    chargeback_by_month = df.groupby('month').apply(
        lambda x: pd.Series({
            '退单率': (x.chargeback == '是').sum() / len(x) * 100,
            '退单数': (x.chargeback == '是').sum()
        })
    ).round(2)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(chargeback_by_month.index, chargeback_by_month['退单率'], 
                color='red', marker='o', linewidth=2)
        ax.fill_between(chargeback_by_month.index, chargeback_by_month['退单率'], alpha=0.2, color='red')
        ax.set_xlabel('月份', fontsize=11)
        ax.set_ylabel('退单率 (%)', fontsize=11)
        ax.set_title('月度退单率趋势', fontsize=13)
        ax.set_xticks(range(1, 13))
        ax.grid(alpha=0.3)
        st.pyplot(fig)
    
    with col2:
        st.dataframe(chargeback_by_month, )

def channel_analysis_module(df):
    st.header("📱 渠道来源分析")
    
    channel_stats = df.groupby('chanelID').agg({
        'userID': 'nunique',
        'orderID': 'count',
        'orderAmount': 'sum'
    }).round(2)
    channel_stats.columns = ['用户数', '订单数', '总销售额']
    channel_stats['总销售额(万)'] = channel_stats['总销售额'] / 10000
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("各渠道用户占比")
        fig, ax = plt.subplots(figsize=(8, 8))
        
        user_counts = channel_stats['用户数']
        colors = plt.cm.Set3(np.linspace(0, 1, len(user_counts)))
        
        wedges, texts, autotexts = ax.pie(
            user_counts, labels=user_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90, labeldistance=1.05
        )
        ax.set_title('各渠道来源用户占比', fontsize=14, color='red')
        plt.setp(texts, fontsize=9)
        st.pyplot(fig)
    
    with col2:
        st.subheader("各渠道销售数据")
        channel_sorted = channel_stats.sort_values('总销售额(万)', ascending=False)
        st.dataframe(channel_sorted, )
    
    st.subheader("📊 渠道销售贡献分析")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    sales_by_channel = channel_stats.sort_values('总销售额(万)', ascending=False)
    bars1 = ax1.barh(range(len(sales_by_channel)), sales_by_channel['总销售额(万)'], 
                      color='skyblue', alpha=0.7)
    ax1.set_yticks(range(len(sales_by_channel)))
    ax1.set_yticklabels(sales_by_channel.index)
    ax1.set_xlabel('销售额 (万元)', fontsize=11)
    ax1.set_title('各渠道销售额排名', fontsize=13)
    
    for i, v in enumerate(sales_by_channel['总销售额(万)']):
        ax1.text(v + 0.5, i, f'{v:.1f}万', va='center')
    
    orders_by_channel = channel_stats.sort_values('订单数', ascending=False)
    bars2 = ax2.barh(range(len(orders_by_channel)), orders_by_channel['订单数'], 
                      color='lightcoral', alpha=0.7)
    ax2.set_yticks(range(len(orders_by_channel)))
    ax2.set_yticklabels(orders_by_channel.index)
    ax2.set_xlabel('订单数', fontsize=11)
    ax2.set_title('各渠道订单数排名', fontsize=13)
    
    for i, v in enumerate(orders_by_channel['订单数']):
        ax2.text(v + 2, i, f'{int(v)}', va='center')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.subheader("📱 平台类型分布")
    
    platform_stats = df.groupby('platformType').agg({
        'orderID': 'count',
        'orderAmount': 'sum'
    }).round(2)
    platform_stats.columns = ['订单数', '销售额']
    platform_stats['销售额(万)'] = platform_stats['销售额'] / 10000
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 6))
        platform_stats_sorted = platform_stats.sort_values('订单数', ascending=False)
        bars = ax.bar(platform_stats_sorted.index, platform_stats_sorted['订单数'], 
                      color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#c2c2f0'], alpha=0.7)
        ax.set_xlabel('平台类型', fontsize=11)
        ax.set_ylabel('订单数', fontsize=11)
        ax.set_title('各平台订单分布', fontsize=13)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        st.pyplot(fig)
    
    with col2:
        st.dataframe(platform_stats[['订单数', '销售额(万)']], )

def user_behavior_module(df):
    st.header("👥 用户行为分析")
    
    weekday_stats = df.groupby('weekday')['orderID'].count()
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    
    st.subheader("📅 周度下单分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#FF9999', '#66B2FF', '#99FF99', '#FFCC99', '#FF99CC', '#99CCFF', '#FFCC00']
        bars = ax.bar(range(7), weekday_stats.values, color=colors, alpha=0.7, width=0.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10)
        
        ax.set_xticks(range(7))
        ax.set_xticklabels(weekday_names, fontsize=11)
        ax.set_ylabel('订单数', fontsize=11)
        ax.set_title('一周内各天订单量分布', fontsize=14, color='red')
        ax.grid(alpha=0.3, axis='y')
        
        st.pyplot(fig)
    
    with col2:
        st.write("**周度订单统计**")
        weekday_df = pd.DataFrame({
            '星期': weekday_names,
            '订单数': weekday_stats.values,
            '占比': (weekday_stats.values / weekday_stats.sum() * 100).round(2)
        })
        st.dataframe(weekday_df, )
        
        max_day = weekday_names[weekday_stats.idxmax() - 1]
        min_day = weekday_names[weekday_stats.idxmin() - 1]
        st.info(f"**高峰日**: {max_day} (订单数: {weekday_stats.max()}) | **低谷日**: {min_day} (订单数: {weekday_stats.min()})")
    
    st.subheader("⏰ 时间段下单分析")
    
    df_time = df.copy()
    df_time['orderHour'] = df_time['orderTime'].dt.hour
    hourly_stats = df_time.groupby('orderHour')['orderID'].count()
    
    fig, ax = plt.subplots(figsize=(14, 6))
    bars = ax.bar(hourly_stats.index, hourly_stats.values, color='#FF7F50', alpha=0.7, width=0.6)
    
    peak_hour = hourly_stats.idxmax()
    for bar in bars:
        height = bar.get_height()
        if bar.get_x() + bar.get_width()/2. == peak_hour:
            ax.text(bar.get_x() + bar.get_width()/2., height + 3,
                    f'{int(height)}', ha='center', va='bottom', fontsize=9, color='red', fontweight='bold')
        else:
            ax.text(bar.get_x() + bar.get_width()/2., height + 3,
                    f'{int(height)}', ha='center', va='bottom', fontsize=8)
    
    ax.set_xlabel('小时 (0-23)', fontsize=12)
    ax.set_ylabel('订单数', fontsize=12)
    ax.set_title('24小时订单量分布', fontsize=14, color='red')
    ax.set_xticks(range(0, 24))
    ax.set_xticklabels([f'{h}:00' for h in range(24)], rotation=45)
    ax.grid(alpha=0.3, axis='y')
    ax.axvline(x=peak_hour, color='red', linestyle='--', alpha=0.5, label=f'高峰时段 {peak_hour}:00')
    ax.legend()
    
    st.pyplot(fig)
    
    st.subheader("💰 用户消费能力分析")
    
    col1, col2, col3 = st.columns(3)
    
    user_spending = df.groupby('userID').agg({
        'orderAmount': 'sum',
        'orderID': 'count'
    })
    user_spending.columns = ['总消费金额', '购买次数']
    
    with col1:
        avg_spending = user_spending['总消费金额'].mean()
        st.metric("平均客单价", f"¥{avg_spending:.2f}")
    
    with col2:
        max_spending = user_spending['总消费金额'].max()
        st.metric("最高消费金额", f"¥{max_spending:.2f}")
    
    with col3:
        avg_purchase_freq = user_spending['购买次数'].mean()
        st.metric("平均购买次数", f"{avg_purchase_freq:.2f}")
    
    fig, ax = plt.subplots(figsize=(10, 5))
    spending_bins = [0, 500, 1000, 2000, 5000, 10000, float('inf')]
    spending_labels = ['0-500', '500-1000', '1000-2000', '2000-5000', '5000-10000', '10000+']
    user_spending['消费区间'] = pd.cut(user_spending['总消费金额'], bins=spending_bins, labels=spending_labels)
    spending_dist = user_spending['消费区间'].value_counts().sort_index()
    
    bars = ax.bar(spending_dist.index, spending_dist.values, color='purple', alpha=0.6, width=0.5)
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom')
    
    ax.set_xlabel('消费金额区间 (元)', fontsize=11)
    ax.set_ylabel('用户数', fontsize=11)
    ax.set_title('用户消费能力分布', fontsize=13)
    ax.grid(alpha=0.3, axis='y')
    
    st.pyplot(fig)

def rfm_module(df):
    st.header("📊 RFM模型分析")
    
    customdf = df.copy()
    customdf = customdf[customdf.chargeback == '否']
    
    if customdf.empty:
        st.warning("没有有效订单数据进行RFM分析")
        return
    
    customdf['orders'] = 1
    customdf['orderDate'] = pd.to_datetime(customdf['orderDate'])
    
    rfmdf = customdf.pivot_table(
        index=['userID'],
        values=['orderAmount', 'orderDate', 'orders'],
        aggfunc={
            'orderDate': 'max',
            'orderAmount': 'sum',
            'orders': 'sum'
        }
    )
    
    max_date = rfmdf['orderDate'].max()
    rfmdf['R'] = (max_date - rfmdf['orderDate']).dt.days
    rfmdf.rename(columns={'orderAmount': 'M', 'orders': 'F'}, inplace=True)
    
    def rfm_func(x):
        level = x.apply(lambda x: "1" if x >= 0 else '0')
        label = level.R + level.F + level.M
        d = {
            '011': '重要价值客户',
            '111': '重要唤回客户',
            '001': '重要深耕客户',
            '101': '重要挽留客户',
            '010': '潜力客户',
            '110': '一般维持客户',
            '000': '新客户',
            '100': '流失客户'
        }
        result = d.get(label, '其他')
        return result
    
    rfmdf['label'] = rfmdf[['R', 'F', 'M']].apply(lambda x: x - x.mean()).apply(rfm_func, axis=1)
    
    st.subheader("📋 RFM核心指标统计")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_R = rfmdf['R'].mean()
        st.metric("平均R值 (最近购买天数)", f"{avg_R:.1f}天")
    
    with col2:
        avg_F = rfmdf['F'].mean()
        st.metric("平均F值 (购买频率)", f"{avg_F:.2f}次")
    
    with col3:
        avg_M = rfmdf['M'].mean()
        st.metric("平均M值 (消费金额)", f"¥{avg_M:.2f}")
    
    st.subheader("👥 用户分类分布")
    
    label_counts = rfmdf['label'].value_counts()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    colors = plt.cm.tab20(np.linspace(0, 1, len(label_counts)))
    bars = ax1.bar(label_counts.index, label_counts.values, color=colors, alpha=0.7, width=0.6)
    
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'{int(height)}', ha='center', va='bottom', fontsize=9)
    
    ax1.set_xlabel('用户类型', fontsize=11)
    ax1.set_ylabel('用户数', fontsize=11)
    ax1.set_title('RFM用户分类分布', fontsize=14, color='red')
    plt.setp(ax1.get_xticklabels(), rotation=45, ha='right')
    ax1.grid(alpha=0.3, axis='y')
    
    wedges, texts, autotexts = ax2.pie(
        label_counts.values, labels=label_counts.index, autopct='%1.1f%%',
        colors=colors, startangle=90
    )
    ax2.set_title('用户类型占比', fontsize=14, color='blue')
    plt.setp(texts, fontsize=8)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.subheader("📊 各类用户详细数据")
    
    user_type_stats = rfmdf.groupby('label').agg({
        'R': ['mean', 'min', 'max'],
        'F': ['mean', 'min', 'max'],
        'M': ['mean', 'min', 'max'],
    }).round(2)
    
    user_type_stats['用户数'] = label_counts
    user_type_stats['占比(%)'] = (label_counts / label_counts.sum() * 100).round(2)
    
    st.dataframe(user_type_stats, )
    
    st.subheader("💡 RFM模型说明")
    
    rfm_info = """
    **RFM模型说明:**
    
    - **R (Recency)**: 最近一次购买距今天数
      - R值越小，表示用户越活跃，购买越近
    
    - **F (Frequency)**: 购买频率
      - F值越大，表示用户购买越频繁，忠诚度越高
    
    - **M (Monetary)**: 消费金额
      - M值越大，表示用户消费能力越强，价值越高
    
    **用户分类策略:**
    - 与平均值比较，高于平均记为1，低于平均记为0
    - 组合RFM值进行分类
    """
    st.markdown(rfm_info)

def repurchase_rate_module(df):
    st.header("🔄 复购率分析")
    
    df_copy = df.copy()
    df_copy['userID_num'] = df_copy['userID'].str[5:]
    
    pivoted_counts = df_copy.pivot_table(
        index='userID_num',
        columns='month',
        values='orderTime',
        aggfunc='count'
    ).fillna(0)
    
    pc_repeat_buy = pivoted_counts.applymap(
        lambda x: 1 if x > 1 else (np.nan if x == 0 else 0)
    )
    
    repurchase_rates = (pc_repeat_buy.sum() / pc_repeat_buy.count()) * 100
    
    st.subheader("📈 月度复购率趋势")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        months = [f'{m}月' for m in repurchase_rates.index]
        ax.plot(months, repurchase_rates.values, color='blue', marker='o', linewidth=2, markersize=8)
        ax.fill_between(months, repurchase_rates.values, alpha=0.2, color='blue')
        
        for x, y in zip(months, repurchase_rates.values):
            ax.annotate(f'{y:.1f}%', xy=(x, y), xytext=(0, 10), textcoords='offset points', fontsize=9)
        
        ax.set_xlabel('月份', fontsize=12)
        ax.set_ylabel('复购率 (%)', fontsize=12)
        ax.set_title('月度复购率变化趋势', fontsize=14, color='red')
        ax.grid(alpha=0.3)
        plt.setp(ax.get_xticklabels(), rotation=45)
        
        st.pyplot(fig)
    
    with col2:
        repurchase_df = pd.DataFrame({
            '月份': [f'{m}月' for m in repurchase_rates.index],
            '复购率(%)': repurchase_rates.values.round(2)
        })
        st.dataframe(repurchase_df, )
        
        avg_repurchase = repurchase_rates.mean()
        max_repurchase = repurchase_rates.max()
        min_repurchase = repurchase_rates.min()
        
        st.info(f"""
        **复购率统计:**
        - 平均复购率: {avg_repurchase:.2f}%
        - 最高复购率: {max_repurchase:.2f}%
        - 最低复购率: {min_repurchase:.2f}%
        """)
    
    st.subheader("📊 用户购买频次分析")
    
    user_purchase_count = pivoted_counts.sum(axis=1)
    purchase_freq = user_purchase_count.value_counts().sort_index()
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    bars = ax.bar(purchase_freq.index.astype(int), purchase_freq.values, color='orange', alpha=0.7, width=0.5)
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                f'{int(height)}', ha='center', va='bottom')
    
    ax.set_xlabel('购买次数', fontsize=11)
    ax.set_ylabel('用户数', fontsize=11)
    ax.set_title('用户购买频次分布', fontsize=13)
    ax.set_xticks(purchase_freq.index.astype(int))
    ax.grid(alpha=0.3, axis='y')
    
    st.pyplot(fig)
    
    st.subheader("💡 复购率定义说明")
    st.markdown("""
    **复购率定义:**
    
    复购率是指在某一时间窗口内消费两次及以上的用户在总消费用户中占比。
    
    **计算方法:**
    - 时间窗口: 自然月
    - 消费2次及以上 → 记为复购用户 (1)
    - 消费1次 → 记为非复购用户 (0)
    - 无消费 → 不计入统计 (NaN)
    
    **复购率 = 复购用户数 / 总消费用户数 × 100%**
    """)

def product_sales_module(df):
    st.header("🛍️ 商品销售分析")
    
    goods_stats = df.groupby('goodsID').agg({
        'orderID': 'count',
        'orderAmount': 'sum',
        'payment': 'sum'
    }).round(2)
    goods_stats.columns = ['销量', '订单金额总额', '实际销售额']
    goods_stats['实际销售额(万)'] = goods_stats['实际销售额'] / 10000
    
    total_sales = goods_stats['实际销售额'].sum()
    total_orders = goods_stats['销量'].sum()
    goods_stats['销售额占比(%)'] = (goods_stats['实际销售额'] / total_sales * 100).round(2)
    goods_stats['销量占比(%)'] = (goods_stats['销量'] / total_orders * 100).round(2)
    
    st.subheader("🏆 商品销量/销售额排名")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("销量TOP10")
        top_sales_qty = goods_stats.nlargest(10, '销量')[['销量', '销量占比(%)']]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = plt.cm.Reds(np.linspace(0.4, 0.9, 10))
        bars = ax.barh(range(10), top_sales_qty['销量'], color=colors, alpha=0.8)
        ax.set_yticks(range(10))
        ax.set_yticklabels(top_sales_qty.index)
        ax.set_xlabel('销量', fontsize=11)
        ax.set_title('商品销量TOP10', fontsize=13)
        ax.invert_yaxis()
        
        for i, v in enumerate(top_sales_qty['销量']):
            ax.text(v + 1, i, f'{int(v)}', va='center')
        
        st.pyplot(fig)
        st.dataframe(top_sales_qty, )
    
    with col2:
        st.subheader("销售额TOP10")
        top_sales_amount = goods_stats.nlargest(10, '实际销售额')[['实际销售额(万)', '销售额占比(%)']]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = plt.cm.Blues(np.linspace(0.4, 0.9, 10))
        bars = ax.barh(range(10), top_sales_amount['实际销售额(万)'], color=colors, alpha=0.8)
        ax.set_yticks(range(10))
        ax.set_yticklabels(top_sales_amount.index)
        ax.set_xlabel('销售额 (万元)', fontsize=11)
        ax.set_title('商品销售额TOP10', fontsize=13)
        ax.invert_yaxis()
        
        for i, v in enumerate(top_sales_amount['实际销售额(万)']):
            ax.text(v + 0.1, i, f'{v:.2f}万', va='center')
        
        st.pyplot(fig)
        st.dataframe(top_sales_amount, )
    
    st.subheader("📊 热销商品 vs 滞销商品对比")
    
    median_sales = goods_stats['销量'].median()
    median_amount = goods_stats['实际销售额'].median()
    
    hot_products = goods_stats[
        (goods_stats['销量'] >= median_sales) & 
        (goods_stats['实际销售额'] >= median_amount)
    ]
    cold_products = goods_stats[
        (goods_stats['销量'] < median_sales) & 
        (goods_stats['实际销售额'] < median_amount)
    ]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"**热销商品数**: {len(hot_products)} 个 (销量≥{int(median_sales)}, 销售额≥¥{median_amount:,.0f})")
        if len(hot_products) > 0:
            st.dataframe(hot_products[['销量', '实际销售额(万)', '销售额占比(%)']].head(10), )
    
    with col2:
        st.warning(f"**滞销商品数**: {len(cold_products)} 个 (销量<{int(median_sales)}, 销售额<¥{median_amount:,.0f})")
        if len(cold_products) > 0:
            st.dataframe(cold_products[['销量', '实际销售额(万)', '销售额占比(%)']].head(10), )
    
    st.subheader("🥧 商品销售贡献占比")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    top10_sales = goods_stats.nlargest(10, '实际销售额')
    other_sales = total_sales - top10_sales['实际销售额'].sum()
    pie_data = list(top10_sales['实际销售额(万)']) + [other_sales / 10000]
    pie_labels = list(top10_sales.index) + ['其他']
    
    colors = plt.cm.Paired(np.linspace(0, 1, len(pie_data)))
    wedges, texts, autotexts = ax1.pie(
        pie_data, labels=pie_labels, autopct='%1.1f%%',
        colors=colors, startangle=90
    )
    ax1.set_title('销售额贡献占比 (TOP10 + 其他)', fontsize=13)
    plt.setp(texts, fontsize=8)
    
    top20_cumsum = goods_stats.nlargest(20, '实际销售额')['销售额占比(%)'].cumsum()
    ax2.plot(range(1, len(top20_cumsum) + 1), top20_cumsum.values, 
             color='green', marker='o', linewidth=2)
    ax2.fill_between(range(1, len(top20_cumsum) + 1), top20_cumsum.values, alpha=0.3, color='green')
    ax2.set_xlabel('商品数量 (按销售额排序)', fontsize=11)
    ax2.set_ylabel('累计销售额占比 (%)', fontsize=11)
    ax2.set_title('商品销售额累计占比 (帕累托分析)', fontsize=13)
    ax2.axhline(y=80, color='red', linestyle='--', alpha=0.5, label='80%线')
    ax2.legend()
    ax2.grid(alpha=0.3)
    ax2.set_xticks(range(1, 21))
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.subheader("📈 商品销售趋势")
    
    df_monthly = df.copy()
    df_monthly['month'] = df_monthly['orderTime'].dt.month
    
    monthly_product = df_monthly.groupby(['month', 'goodsID']).agg({
        'orderID': 'count',
        'payment': 'sum'
    }).reset_index()
    
    top5_products = goods_stats.nlargest(5, '销量').index
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    colors = ['blue', 'red', 'green', 'orange', 'purple']
    for i, product in enumerate(top5_products):
        product_data = monthly_product[monthly_product['goodsID'] == product]
        ax1.plot(product_data['month'], product_data['orderID'], 
                marker='o', label=product, color=colors[i], linewidth=1.5)
    
    ax1.set_xlabel('月份', fontsize=11)
    ax1.set_ylabel('销量', fontsize=11)
    ax1.set_title('TOP5商品月度销量趋势', fontsize=13)
    ax1.set_xticks(range(1, 13))
    ax1.legend(loc='best', fontsize=8)
    ax1.grid(alpha=0.3)
    
    for i, product in enumerate(top5_products):
        product_data = monthly_product[monthly_product['goodsID'] == product]
        ax2.plot(product_data['month'], product_data['payment']/10000, 
                marker='s', label=product, color=colors[i], linewidth=1.5)
    
    ax2.set_xlabel('月份', fontsize=11)
    ax2.set_ylabel('销售额 (万元)', fontsize=11)
    ax2.set_title('TOP5商品月度销售额趋势', fontsize=13)
    ax2.set_xticks(range(1, 13))
    ax2.legend(loc='best', fontsize=8)
    ax2.grid(alpha=0.3)
    
    plt.tight_layout()
    st.pyplot(fig)

def anomaly_detection_module(df):
    st.header("⚠️ 异常交易检测")
    
    df_anomaly = df.copy()
    
    anomalies = pd.DataFrame()
    anomaly_reasons = []
    
    st.subheader("🔍 异常检测规则")
    
    col1, col2 = st.columns(2)
    
    with col1:
        amount_threshold = st.slider("大额订单阈值 (订单金额超过平均值倍数)", 2.0, 10.0, 3.0, 0.5)
        frequency_threshold = st.slider("高频下单阈值 (同一用户下单次数)", 3, 20, 5, 1)
    
    with col2:
        discount_threshold = st.slider("异常折扣阈值 (<= 该值视为异常)", 0.1, 0.8, 0.5, 0.05)
        paytime_threshold = st.slider("异常支付间隔阈值 (秒, > 该值视为异常)", 600, 3600, 1800, 300)
    
    mean_order_amount = df_anomaly['orderAmount'].mean()
    high_amount_threshold = mean_order_amount * amount_threshold
    
    large_amount_anomalies = df_anomaly[df_anomaly['orderAmount'] > high_amount_threshold].copy()
    if len(large_amount_anomalies) > 0:
        large_amount_anomalies['异常类型'] = '大额订单'
        large_amount_anomalies['异常原因'] = f'订单金额¥{mean_order_amount:,.0f}的{amount_threshold}倍以上 (阈值: ¥{high_amount_threshold:,.0f})'
        anomalies = pd.concat([anomalies, large_amount_anomalies])
    
    user_order_count = df_anomaly.groupby('userID')['orderID'].count()
    high_freq_users = user_order_count[user_order_count >= frequency_threshold].index
    high_freq_anomalies = df_anomaly[df_anomaly['userID'].isin(high_freq_users)].copy()
    if len(high_freq_anomalies) > 0:
        high_freq_anomalies['异常类型'] = '高频下单'
        high_freq_anomalies['异常原因'] = f'同一用户下单{frequency_threshold}次及以上'
        anomalies = pd.concat([anomalies, high_freq_anomalies])
    
    discount_anomalies = df_anomaly[
        (df_anomaly['discount'] <= discount_threshold) & 
        (df_anomaly['discount'] > 0)
    ].copy()
    if len(discount_anomalies) > 0:
        discount_anomalies['异常类型'] = '异常折扣'
        discount_anomalies['异常原因'] = f'折扣率≤{discount_threshold} (异常低价)'
        anomalies = pd.concat([anomalies, discount_anomalies])
    
    paytime_anomalies = df_anomaly[df_anomaly['payinterval'] > paytime_threshold].copy()
    if len(paytime_anomalies) > 0:
        paytime_anomalies['异常类型'] = '异常支付间隔'
        paytime_anomalies['异常原因'] = f'支付间隔>{paytime_threshold}秒 ({paytime_threshold/60:.0f}分钟)'
        anomalies = pd.concat([anomalies, paytime_anomalies])
    
    early_pay_anomalies = df_anomaly[df_anomaly['payinterval'] < 0].copy()
    if len(early_pay_anomalies) > 0:
        early_pay_anomalies['异常类型'] = '支付时间异常'
        early_pay_anomalies['异常原因'] = '支付时间早于下单时间'
        anomalies = pd.concat([anomalies, early_pay_anomalies])
    
    anomalies = anomalies.drop_duplicates(subset=['orderID'], keep='first')
    
    st.subheader("📊 异常交易概览")
    
    if len(anomalies) > 0:
        anomaly_type_counts = anomalies['异常类型'].value_counts()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("总异常订单数", f"{len(anomalies)}")
        
        with col2:
            anomaly_rate = len(anomalies) / len(df) * 100
            st.metric("异常率", f"{anomaly_rate:.2f}%")
        
        with col3:
            st.metric("异常类型数", f"{len(anomaly_type_counts)}")
        
        st.subheader("📈 异常类型分布")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = plt.cm.Set2(np.linspace(0, 1, len(anomaly_type_counts)))
        bars = ax1.bar(anomaly_type_counts.index, anomaly_type_counts.values, color=colors, alpha=0.7, width=0.5)
        
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{int(height)}', ha='center', va='bottom')
        
        ax1.set_xlabel('异常类型', fontsize=11)
        ax1.set_ylabel('订单数', fontsize=11)
        ax1.set_title('各类型异常订单数量', fontsize=13)
        plt.setp(ax1.get_xticklabels(), rotation=45, ha='right')
        ax1.grid(alpha=0.3, axis='y')
        
        wedges, texts, autotexts = ax2.pie(
            anomaly_type_counts.values, labels=anomaly_type_counts.index, autopct='%1.1f%%',
            colors=colors, startangle=90
        )
        ax2.set_title('异常类型占比', fontsize=13)
        plt.setp(texts, fontsize=9)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        st.subheader("🔍 异常点散点图")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.scatter(df['orderAmount'], df['discount'], c='blue', alpha=0.3, label='正常订单', s=20)
        
        anomaly_colors = {
            '大额订单': 'red',
            '高频下单': 'orange',
            '异常折扣': 'green',
            '异常支付间隔': 'purple',
            '支付时间异常': 'brown'
        }
        
        for anomaly_type, color in anomaly_colors.items():
            type_anomalies = anomalies[anomalies['异常类型'] == anomaly_type]
            if len(type_anomalies) > 0:
                ax.scatter(type_anomalies['orderAmount'], type_anomalies['discount'], 
                          c=color, s=80, marker='*', label=anomaly_type, alpha=0.8, edgecolors='black')
        
        ax.axvline(x=high_amount_threshold, color='red', linestyle='--', alpha=0.5, label='大额阈值')
        ax.axhline(y=discount_threshold, color='green', linestyle='--', alpha=0.5, label='折扣阈值')
        
        ax.set_xlabel('订单金额 (元)', fontsize=11)
        ax.set_ylabel('折扣率', fontsize=11)
        ax.set_title('异常订单散点图 (订单金额 vs 折扣率)', fontsize=13)
        ax.legend(loc='best', fontsize=8)
        ax.grid(alpha=0.3)
        
        st.pyplot(fig)
        
        st.subheader("📉 交易波动预警")
        
        daily_stats = df_anomaly.groupby(df_anomaly['orderDate']).agg({
            'orderID': 'count',
            'orderAmount': 'sum'
        })
        daily_stats.columns = ['日订单数', '日销售额']
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        mean_orders = daily_stats['日订单数'].mean()
        std_orders = daily_stats['日订单数'].std()
        upper_bound_orders = mean_orders + 2 * std_orders
        lower_bound_orders = mean_orders - 2 * std_orders
        
        ax1.plot(daily_stats.index, daily_stats['日订单数'], color='blue', linewidth=1, label='日订单数')
        ax1.axhline(y=mean_orders, color='green', linestyle='-', label=f'平均值 ({mean_orders:.0f})')
        ax1.axhline(y=upper_bound_orders, color='red', linestyle='--', label=f'上预警线 (μ+2σ)')
        ax1.axhline(y=lower_bound_orders, color='red', linestyle='--', label=f'下预警线 (μ-2σ)')
        
        high_order_days = daily_stats[daily_stats['日订单数'] > upper_bound_orders]
        low_order_days = daily_stats[daily_stats['日订单数'] < lower_bound_orders]
        
        if len(high_order_days) > 0:
            ax1.scatter(high_order_days.index, high_order_days['日订单数'], 
                       c='red', s=100, marker='^', label='异常高峰')
        if len(low_order_days) > 0:
            ax1.scatter(low_order_days.index, low_order_days['日订单数'], 
                       c='orange', s=100, marker='v', label='异常低谷')
        
        ax1.set_ylabel('订单数', fontsize=11)
        ax1.set_title('日订单数波动预警 (μ±2σ)', fontsize=13)
        ax1.legend(loc='best', fontsize=8)
        ax1.grid(alpha=0.3)
        
        mean_sales = daily_stats['日销售额'].mean()
        std_sales = daily_stats['日销售额'].std()
        upper_bound_sales = mean_sales + 2 * std_sales
        lower_bound_sales = mean_sales - 2 * std_sales
        
        ax2.plot(daily_stats.index, daily_stats['日销售额']/10000, color='purple', linewidth=1, label='日销售额')
        ax2.axhline(y=mean_sales/10000, color='green', linestyle='-', label=f'平均值 ({mean_sales/10000:.1f}万)')
        ax2.axhline(y=upper_bound_sales/10000, color='red', linestyle='--', label='上预警线 (μ+2σ)')
        ax2.axhline(y=lower_bound_sales/10000, color='red', linestyle='--', label='下预警线 (μ-2σ)')
        
        ax2.set_xlabel('日期', fontsize=11)
        ax2.set_ylabel('销售额 (万元)', fontsize=11)
        ax2.set_title('日销售额波动预警 (μ±2σ)', fontsize=13)
        ax2.legend(loc='best', fontsize=8)
        ax2.grid(alpha=0.3)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        st.subheader("📋 异常订单详情")
        
        display_cols = ['orderID', 'userID', 'goodsID', 'orderAmount', 'payment', 
                       'discount', 'chanelID', 'platformType', 'orderTime', '异常类型', '异常原因']
        
        display_anomalies = anomalies[display_cols].copy()
        display_anomalies.columns = ['订单编号', '用户编号', '商品编号', '订单金额', '支付金额',
                                     '折扣率', '渠道', '平台', '下单时间', '异常类型', '异常原因']
        
        st.dataframe(display_anomalies, )
        
        st.subheader("📝 检测规则说明")
        
        st.markdown(f"""
        **本次检测使用的规则:**
        
        1. **大额订单**: 订单金额 > ¥{high_amount_threshold:,.0f} (平均值¥{mean_order_amount:,.0f}的{amount_threshold}倍)
        2. **高频下单**: 同一用户下单 ≥ {frequency_threshold} 次
        3. **异常折扣**: 折扣率 ≤ {discount_threshold} (异常低价)
        4. **异常支付间隔**: 下单到支付时间 > {paytime_threshold}秒 ({paytime_threshold/60:.0f}分钟)
        5. **支付时间异常**: 支付时间早于下单时间
        
        **波动预警规则 (μ±2σ):**
        - 日订单数平均值: {mean_orders:.0f}, 标准差: {std_orders:.0f}
        - 日销售额平均值: ¥{mean_sales:,.0f}, 标准差: ¥{std_sales:,.0f}
        """)
        
        if len(high_order_days) > 0 or len(low_order_days) > 0:
            st.warning(f"**波动预警提示:** 发现 {len(high_order_days)} 个异常高峰日, {len(low_order_days)} 个异常低谷日, 建议关注!")
    else:
        st.success("✅ 未检测到异常订单!")
        st.info("""
        **检测规则:**
        - 大额订单: 订单金额超过平均值的3倍
        - 高频下单: 同一用户下单5次及以上
        - 异常折扣: 折扣率≤0.5
        - 异常支付间隔: 支付间隔>1800秒
        """)

def main():
    st.sidebar.title("🏪 电商数据分析系统")
    st.sidebar.markdown("---")
    
    data_file, data_name = sidebar_data_selection()
    
    if not os.path.exists(data_file):
        st.error(f"数据文件不存在: {data_file}")
        st.info("请先运行 generate_sample_data.py 生成虚拟数据")
        return
    
    with st.spinner(f"正在加载 {data_name}..."):
        df = load_and_clean_data(data_file)
    
    st.sidebar.markdown("---")
    st.sidebar.header("📊 分析模块")
    
    module = st.sidebar.radio(
        "请选择分析模块",
        [
            "📊 电商数据分析报告",
            "📈 销售趋势分析",
            "📱 渠道来源分析",
            "👥 用户行为分析",
            "📊 RFM模型分析",
            "🔄 复购率分析",
            "🛍️ 商品销售分析",
            "⚠️ 异常交易检测"
        ]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"""
    **当前数据集:** {data_name}
    **数据记录数:** {len(df):,} 条
    """)
    
    if module == "📊 电商数据分析报告":
        overview_module(df)
    elif module == "📈 销售趋势分析":
        sales_trend_module(df)
    elif module == "📱 渠道来源分析":
        channel_analysis_module(df)
    elif module == "👥 用户行为分析":
        user_behavior_module(df)
    elif module == "📊 RFM模型分析":
        rfm_module(df)
    elif module == "🔄 复购率分析":
        repurchase_rate_module(df)
    elif module == "🛍️ 商品销售分析":
        product_sales_module(df)
    elif module == "⚠️ 异常交易检测":
        anomaly_detection_module(df)

if __name__ == "__main__":
    main()
