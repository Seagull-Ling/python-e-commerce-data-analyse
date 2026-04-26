import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_ecommerce_data(n_records=1000, seed=42, data_variant=1):
    np.random.seed(seed)
    random.seed(seed)
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2020, 12, 31)
    
    channels = ['渠道-0007', '渠道-0283', '渠道-0330', '渠道-0396', '渠道-0530', 
                '渠道-0765', '渠道-0896', '渠道-9527']
    platforms = ['APP', 'WEB', 'WechatMP', 'ALiMP', 'MiniProgram']
    goods_prefix = ['PR000', 'PR001', 'PR002', 'PR003', 'PR004', 'PR005', 'PR006', 'PR007', 'PR008', 'PR009']
    
    if data_variant == 1:
        order_amount_mean, order_amount_std = 1000, 800
        peak_month = 11
    elif data_variant == 2:
        order_amount_mean, order_amount_std = 800, 600
        peak_month = 6
    else:
        order_amount_mean, order_amount_std = 1200, 1000
        peak_month = 12
    
    data = []
    for i in range(n_records):
        id_val = i + 1
        
        days = random.randint(0, (end_date - start_date).days)
        order_time = start_date + timedelta(days=days, hours=random.randint(0, 23), 
                                             minutes=random.randint(0, 59), seconds=random.randint(0, 59))
        
        if data_variant == 1:
            month_factor = 1 + 0.5 * np.sin((order_time.month - peak_month) * np.pi / 6)
        elif data_variant == 2:
            month_factor = 1 + 0.3 * np.cos((order_time.month - peak_month) * np.pi / 6)
        else:
            month_factor = 1 + 0.4 * (1 if order_time.month in [6, 11, 12] else 0)
        
        pay_interval = int(np.random.exponential(60))
        if random.random() < 0.05:
            pay_interval = random.randint(1800, 3600)
        
        pay_time = order_time + timedelta(seconds=pay_interval)
        
        order_amount = max(50, np.random.normal(order_amount_mean, order_amount_std) * month_factor)
        discount = random.choice([0.7, 0.8, 0.85, 0.9, 0.95, 1.0])
        if random.random() < 0.1:
            discount = random.uniform(0.5, 0.7)
        payment = order_amount * discount
        
        chargeback = '是' if random.random() < 0.13 else '否'
        
        goods_num = str(random.randint(0, 999)).zfill(3)
        goods_id = random.choice(goods_prefix) + goods_num
        if random.random() < 0.02:
            goods_id = 'PR000000'
        
        chanel_id = random.choice(channels)
        if random.random() < 0.05:
            chanel_id = None
        
        record = {
            'id': id_val,
            'orderID': f'sys-2020-{random.randint(100000000, 999999999)}',
            'userID': f'user-{random.randint(100000, 299999)}',
            'goodsID': goods_id,
            'orderAmount': round(order_amount, 2),
            'payment': round(payment, 2),
            'chanelID': chanel_id,
            'platformType': random.choice(platforms),
            'orderTime': order_time,
            'payTime': pay_time,
            'chargeback': chargeback
        }
        data.append(record)
    
    df = pd.DataFrame(data)
    df = df.set_index('id')
    
    df['orderTime'] = pd.to_datetime(df['orderTime'])
    df['payTime'] = pd.to_datetime(df['payTime'])
    
    return df

def main():
    print("正在生成3份虚拟电商数据...")
    
    data1 = generate_ecommerce_data(1000, seed=42, data_variant=1)
    data2 = generate_ecommerce_data(1000, seed=100, data_variant=2)
    data3 = generate_ecommerce_data(1000, seed=200, data_variant=3)
    
    data1.to_excel('data/sample_data_1.xlsx', index=True)
    data2.to_excel('data/sample_data_2.xlsx', index=True)
    data3.to_excel('data/sample_data_3.xlsx', index=True)
    
    print(f"数据1已生成: {len(data1)} 条记录")
    print(f"数据2已生成: {len(data2)} 条记录")
    print(f"数据3已生成: {len(data3)} 条记录")
    print("\n数据已保存到 data/ 目录下")
    
    print("\n数据1（双11高峰型）概况：")
    print(data1.describe())
    
    print("\n数据2（年中促销型）概况：")
    print(data2.describe())
    
    print("\n数据3（年末冲刺型）概况：")
    print(data3.describe())

if __name__ == "__main__":
    import os
    if not os.path.exists('data'):
        os.makedirs('data')
    main()
