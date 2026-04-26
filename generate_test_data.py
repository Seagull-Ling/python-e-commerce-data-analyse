import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_order_id(index, year=2020):
    """生成订单编号：sys-年份-随机数字"""
    return f"sys-{year}-{random.randint(100000000, 999999999)}"

def generate_user_id():
    """生成用户编号：user-数字"""
    return f"user-{random.randint(100000, 299999)}"

def generate_goods_id():
    """生成商品编号：PR+数字"""
    goods_ids = [
        'PR000001', 'PR000002', 'PR000003', 'PR000004', 'PR000005',
        'PR000010', 'PR000015', 'PR000020', 'PR000025', 'PR000030',
        'PR000056', 'PR000064', 'PR000073', 'PR000081', 'PR000092',
        'PR000105', 'PR000120', 'PR000135', 'PR000150', 'PR000165',
        'PR000200', 'PR000253', 'PR000300', 'PR000369', 'PR000400',
        'PR000450', 'PR000499', 'PR000564', 'PR000600', 'PR000700',
        'PR000709', 'PR000768', 'PR000782', 'PR000800', 'PR000813',
        'PR000900', 'PR000938', 'PR000999'
    ]
    return random.choice(goods_ids)

def generate_chanel_id():
    """生成渠道编号"""
    chanels = [
        '渠道-0007', '渠道-0283', '渠道-0330', '渠道-0396', '渠道-0530',
        '渠道-0765', '渠道-0896', '渠道-9527'
    ]
    weights = [0.15, 0.08, 0.12, 0.20, 0.05, 0.18, 0.10, 0.12]
    return random.choices(chanels, weights=weights, k=1)[0]

def generate_platform_type():
    """生成平台类型"""
    platforms = ['WechatMP', 'APP', 'ALiMP', 'WEB']
    weights = [0.40, 0.30, 0.20, 0.10]
    return random.choices(platforms, weights=weights, k=1)[0]

def generate_random_date(start_date, end_date):
    """生成随机日期"""
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randrange(days_between)
    random_seconds = random.randint(0, 86399)
    return start_date + timedelta(days=random_days, seconds=random_seconds)

def generate_order_amount():
    """生成订单金额 - 基于实际数据分布"""
    base_amounts = [
        np.random.normal(200, 50),
        np.random.normal(500, 150),
        np.random.normal(800, 200),
        np.random.normal(1200, 300),
        np.random.normal(2000, 500),
        np.random.normal(5000, 1000),
        np.random.normal(10000, 2000)
    ]
    weights = [0.20, 0.30, 0.25, 0.15, 0.06, 0.03, 0.01]
    amount = random.choices(base_amounts, weights=weights, k=1)[0]
    return round(max(10, amount), 2)

def generate_discount():
    """生成折扣率"""
    discounts = [1.0, 0.98, 0.96, 0.95, 0.92, 0.90, 0.88, 0.85, 0.80]
    weights = [0.35, 0.20, 0.15, 0.10, 0.08, 0.05, 0.03, 0.02, 0.02]
    return random.choices(discounts, weights=weights, k=1)[0]

def generate_chargeback():
    """生成退单标识"""
    return random.choices(['是', '否'], weights=[0.13, 0.87], k=1)[0]

def generate_seasonal_multiplier(month):
    """生成季节性乘数 - 模拟旺季淡季"""
    seasonal_factors = {
        1: 0.7, 2: 0.6, 3: 0.8, 4: 0.9, 5: 1.0, 6: 1.1,
        7: 1.2, 8: 1.3, 9: 1.1, 10: 1.4, 11: 1.6, 12: 2.0
    }
    return seasonal_factors.get(month, 1.0)

def generate_dataset(num_records, start_year=2020, dataset_name='dataset1'):
    """生成完整的测试数据集"""
    print(f"正在生成 {dataset_name}，共 {num_records} 条记录...")
    
    data = []
    start_date = datetime(start_year, 1, 1)
    end_date = datetime(start_year, 12, 31)
    
    users = {}
    
    for i in range(1, num_records + 1):
        order_id = generate_order_id(i, start_year)
        user_id = generate_user_id()
        goods_id = generate_goods_id()
        chanel_id = generate_chanel_id()
        platform_type = generate_platform_type()
        chargeback = generate_chargeback()
        
        order_time = generate_random_date(start_date, end_date)
        pay_interval = random.randint(5, 1800)
        pay_time = order_time + timedelta(seconds=pay_interval)
        
        seasonal_mult = generate_seasonal_multiplier(order_time.month)
        base_amount = generate_order_amount()
        order_amount = round(base_amount * seasonal_mult, 2)
        
        discount = generate_discount()
        payment = round(order_amount * discount, 2)
        
        if user_id not in users:
            users[user_id] = {
                'total_orders': 0,
                'first_order_date': order_time,
                'total_spent': 0
            }
        users[user_id]['total_orders'] += 1
        users[user_id]['total_spent'] += payment
        
        record = {
            'id': i,
            'orderID': order_id,
            'userID': user_id,
            'goodsID': goods_id,
            'orderAmount': order_amount,
            'payment': payment,
            'chanelID': chanel_id,
            'platformType': platform_type,
            'orderTime': order_time,
            'payTime': pay_time,
            'chargeback': chargeback
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    df.set_index('id', inplace=True)
    
    return df

def save_datasets():
    """保存3份测试数据"""
    if not os.path.exists('data'):
        os.makedirs('data')
    
    print("=" * 50)
    print("开始生成测试数据...")
    print("=" * 50)
    
    df1 = generate_dataset(1000, 2020, 'dataset1 (2020年数据)')
    df1.to_excel('data/order2020_1.xlsx')
    print(f"已保存: data/order2020_1.xlsx, 共 {len(df1)} 条记录")
    
    df2 = generate_dataset(1000, 2024, 'dataset2 (2024年数据)')
    df2.to_excel('data/order2024_1.xlsx')
    print(f"已保存: data/order2024_1.xlsx, 共 {len(df2)} 条记录")
    
    df3 = generate_dataset(1000, 2025, 'dataset3 (2025年数据)')
    df3.to_excel('data/order2025_1.xlsx')
    print(f"已保存: data/order2025_1.xlsx, 共 {len(df3)} 条记录")
    
    print("=" * 50)
    print("测试数据生成完成！")
    print("=" * 50)
    
    print("\n数据统计:")
    for i, df in enumerate([df1, df2, df3], 1):
        print(f"\n--- Dataset {i} ---")
        print(f"订单总数: {len(df)}")
        print(f"用户总数: {df['userID'].nunique()}")
        print(f"商品总数: {df['goodsID'].nunique()}")
        print(f"总GMV: {df['orderAmount'].sum():.2f}")
        print(f"实际支付总额: {df['payment'].sum():.2f}")
        print(f"退单率: {len(df[df['chargeback']=='是'])/len(df)*100:.2f}%")

if __name__ == '__main__':
    save_datasets()
