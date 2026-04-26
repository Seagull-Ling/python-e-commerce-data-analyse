import pandas as pd
import datetime
import numpy as np
import streamlit as st

try:
    @st.cache_data(show_spinner="正在加载数据...")
    def load_and_clean_data(file_path):
        return _load_and_clean_data_internal(file_path)
except AttributeError:
    @st.cache(show_spinner="正在加载数据...", allow_output_mutation=True)
    def load_and_clean_data(file_path):
        return _load_and_clean_data_internal(file_path)

def _load_and_clean_data_internal(file_path):
    df = pd.read_excel(file_path, index_col='id')
    
    df['orderTime'] = pd.to_datetime(df['orderTime'])
    df['payTime'] = pd.to_datetime(df['payTime'])
    
    df['payinterval'] = (df.payTime - df.orderTime).dt.total_seconds()
    
    df = df[(df.payinterval <= 1800) & (df.payinterval >= 0)]
    
    df = df[(df.orderAmount >= 0) & (df.payment >= 0)]
    
    df = df[~df.orderID.duplicated()]
    
    df = df[df.goodsID != 'PR000000']
    
    if df['chanelID'].isnull().any():
        df['chanelID'].fillna(value=df.chanelID.mode()[0], inplace=True)
    
    if 'platformType' in df.columns:
        df['platformType'] = df['platformType'].str.replace(" ", "")
    
    df['discount'] = (df.payment / df.orderAmount)
    
    mask = df['discount'] > 1
    if mask.any():
        meanDiscount = df[df['discount'] <= 1].discount.mean()
        df.loc[mask, 'payment'] = df.loc[mask, 'orderAmount'] * meanDiscount
        df.loc[mask, 'discount'] = meanDiscount
    
    df['discount'] = round((df.payment / df.orderAmount), 2)
    
    df['month'] = df['orderTime'].dt.month
    df['weekday'] = df['orderTime'].dt.dayofweek + 1
    df['orderDate'] = df['orderTime'].dt.date
    df['hour'] = df['orderTime'].dt.hour
    
    return df

def get_overview_stats(df):
    gmv = df.orderAmount.sum()
    total_payment = df.payment.sum()
    actual_sales = df[df.chargeback == "否"].payment.sum()
    order_count = df.orderID.nunique()
    chargeback_count = df[df.chargeback == "是"].orderID.size
    chargeback_rate = chargeback_count / order_count if order_count > 0 else 0
    user_count = df.userID.nunique()
    
    avg_order_value = df.orderAmount.mean()
    avg_payment = df.payment.mean()
    avg_discount = df.discount.mean()
    
    return {
        'gmv': gmv,
        'total_payment': total_payment,
        'actual_sales': actual_sales,
        'order_count': order_count,
        'chargeback_count': chargeback_count,
        'chargeback_rate': chargeback_rate,
        'user_count': user_count,
        'avg_order_value': avg_order_value,
        'avg_payment': avg_payment,
        'avg_discount': avg_discount
    }

def get_monthly_sales(df):
    monthly = df.groupby('month').agg({
        'orderAmount': 'sum',
        'payment': 'sum',
        'orderID': 'nunique'
    }).reset_index()
    
    monthly_no_chargeback = df[df.chargeback == "否"].groupby('month').agg({
        'payment': 'sum'
    }).reset_index()
    
    monthly = monthly.merge(monthly_no_chargeback, on='month', suffixes=('', '_no_chargeback'))
    monthly.columns = ['month', 'GMV', '销售额', '订单数', '不含退单销售额']
    
    return monthly

def get_channel_distribution(df):
    channel = df.groupby('chanelID')['userID'].count().reset_index()
    channel.columns = ['渠道', '用户数']
    channel = channel.sort_values('用户数', ascending=False)
    return channel

def get_platform_distribution(df):
    platform = df.groupby('platformType')['userID'].count().reset_index()
    platform.columns = ['平台', '用户数']
    platform = platform.sort_values('用户数', ascending=False)
    return platform

def get_weekday_distribution(df):
    weekday = df.groupby('weekday')['orderID'].count().reset_index()
    weekday.columns = ['weekday', '订单数']
    
    weekday_map = {1: '周一', 2: '周二', 3: '周三', 4: '周四', 5: '周五', 6: '周六', 7: '周日'}
    weekday['星期'] = weekday['weekday'].map(weekday_map)
    
    weekday_order = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    weekday['星期'] = pd.Categorical(weekday['星期'], categories=weekday_order, ordered=True)
    weekday = weekday.sort_values('星期')
    
    return weekday

def get_hourly_distribution(df):
    df1 = df.copy()
    df1['time_slot'] = df1['hour'].apply(lambda x: f"{x:02d}:00-{x+1:02d}:00")
    
    hourly = df1.groupby('time_slot')['orderID'].count().reset_index()
    hourly.columns = ['时间段', '订单数']
    
    return hourly

def calculate_rfm(df):
    customdf = df.copy()
    customdf = customdf[customdf.chargeback == '否']
    
    if customdf.empty:
        return pd.DataFrame()
    
    customdf.set_index('userID', drop=True, inplace=True)
    customdf['orders'] = 1
    
    rfmdf = customdf.pivot_table(
        index=['userID'],
        values=['orderAmount', 'orderDate', 'orders'],
        aggfunc={
            'orderDate': 'max',
            'orderAmount': 'sum',
            'orders': 'sum'
        }
    )
    
    if 'orderDate' in rfmdf.columns:
        max_date = rfmdf.orderDate.max()
        rfmdf['R'] = (max_date - rfmdf.orderDate).dt.days
    else:
        rfmdf['R'] = 0
    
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
        return d.get(label, '未知')
    
    rfmdf['label'] = rfmdf[['R', 'F', 'M']].apply(lambda x: x - x.mean()).apply(rfm_func, axis=1)
    
    return rfmdf

def calculate_repurchase_rate(df):
    if 'userID' not in df.columns or 'month' not in df.columns:
        return pd.DataFrame()
    
    pivoted_counts = df.pivot_table(
        index='userID',
        columns='month',
        values='orderTime',
        aggfunc='count'
    ).fillna(0)
    
    def convert_repeat(x):
        if x > 1:
            return 1
        elif x == 0:
            return np.nan
        else:
            return 0
    
    pcRepeatBuy = pivoted_counts.applymap(convert_repeat)
    
    repurchase_rate = (pcRepeatBuy.sum() / pcRepeatBuy.count()).reset_index()
    repurchase_rate.columns = ['month', '复购率']
    repurchase_rate['复购率'] = repurchase_rate['复购率'].fillna(0)
    
    return repurchase_rate, pivoted_counts

def get_product_sales(df):
    product_sales = df.groupby('goodsID').agg({
        'orderID': 'count',
        'orderAmount': 'sum',
        'payment': 'sum'
    }).reset_index()
    
    product_sales.columns = ['商品ID', '销量', '订单金额', '实际支付']
    product_sales = product_sales.sort_values('销量', ascending=False)
    
    return product_sales

def filter_by_date(df, start_date, end_date):
    mask = (df['orderTime'].dt.date >= start_date) & (df['orderTime'].dt.date <= end_date)
    return df.loc[mask].copy()
