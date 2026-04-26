import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def detect_anomalies(df):
    df_anomaly = df.copy()
    anomalies = []
    
    order_amount_mean = df['orderAmount'].mean()
    order_amount_std = df['orderAmount'].std()
    large_order_threshold = order_amount_mean + 3 * order_amount_std
    
    df_anomaly['is_large_order'] = df['orderAmount'] > large_order_threshold
    
    user_order_count = df.groupby('userID')['orderID'].count().reset_index()
    user_order_count.columns = ['userID', 'order_count']
    
    order_count_mean = user_order_count['order_count'].mean()
    order_count_std = user_order_count['order_count'].std()
    high_freq_threshold = order_count_mean + 2 * order_count_std
    
    high_freq_users = user_order_count[user_order_count['order_count'] >= high_freq_threshold]['userID'].tolist()
    df_anomaly['is_high_freq'] = df['userID'].isin(high_freq_users)
    
    df_anomaly['discount'] = df['payment'] / df['orderAmount']
    abnormal_discount_mask = (df_anomaly['discount'] < 0.5) | (df_anomaly['discount'] > 1.0)
    df_anomaly['is_abnormal_discount'] = abnormal_discount_mask
    
    df_anomaly['payinterval'] = (df['payTime'] - df['orderTime']).dt.total_seconds()
    fast_pay_mask = df_anomaly['payinterval'] < 2
    slow_pay_mask = df_anomaly['payinterval'] > 1800
    df_anomaly['is_abnormal_paytime'] = fast_pay_mask | slow_pay_mask
    
    df_anomaly['anomaly_types'] = ''
    df_anomaly['anomaly_reasons'] = ''
    
    for idx, row in df_anomaly.iterrows():
        reasons = []
        if row['is_large_order']:
            reasons.append('大额订单')
        if row['is_high_freq']:
            reasons.append('高频下单')
        if row['is_abnormal_discount']:
            reasons.append('异常折扣')
        if row['is_abnormal_paytime']:
            if row['payinterval'] < 2:
                reasons.append('支付过快')
            else:
                reasons.append('支付过慢')
        
        if reasons:
            df_anomaly.at[idx, 'anomaly_types'] = ','.join(reasons)
            df_anomaly.at[idx, 'is_anomaly'] = True
        else:
            df_anomaly.at[idx, 'is_anomaly'] = False
    
    return df_anomaly, {
        'large_order_threshold': large_order_threshold,
        'high_freq_threshold': high_freq_threshold,
        'order_amount_mean': order_amount_mean,
        'order_amount_std': order_amount_std
    }

def render_anomaly_page(df):
    st.title("⚠️ 异常交易检测")
    st.markdown("---")
    
    st.subheader("📖 检测规则说明")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.info("""
        **🔴 大额订单**
        - 订单金额 > 均值 + 3倍标准差
        - 可能是刷单或异常下单
        """)
    
    with col2:
        st.info("""
        **🔴 高频下单**
        - 同一用户下单次数 > 均值 + 2倍标准差
        - 可能是机器刷单或恶意下单
        """)
    
    with col3:
        st.info("""
        **🔴 异常折扣**
        - 折扣率 < 50% 或 > 100%
        - 可能是系统bug或异常优惠
        """)
    
    with col4:
        st.info("""
        **🔴 异常支付时间**
        - 支付时间 < 2秒（过快）
        - 或 > 30分钟（过慢）
        - 可能是异常交易
        """)
    
    st.markdown("---")
    
    df_anomaly, thresholds = detect_anomalies(df)
    
    anomaly_df = df_anomaly[df_anomaly['is_anomaly'] == True].copy()
    normal_df = df_anomaly[df_anomaly['is_anomaly'] == False].copy()
    
    st.subheader("📊 异常检测概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📦 总订单数",
            value=f"{len(df)}",
        )
    
    with col2:
        anomaly_count = len(anomaly_df)
        anomaly_pct = anomaly_count / len(df) * 100
        st.metric(
            label="⚠️ 异常订单数",
            value=f"{anomaly_count}",
            delta=f"{anomaly_pct:.2f}%"
        )
    
    with col3:
        large_order_count = len(df_anomaly[df_anomaly['is_large_order'] == True])
        st.metric(
            label="💰 大额订单",
            value=f"{large_order_count}",
        )
    
    with col4:
        high_freq_count = len(df_anomaly[df_anomaly['is_high_freq'] == True])
        st.metric(
            label="🔄 高频订单",
            value=f"{high_freq_count}",
        )
    
    st.markdown("---")
    
    st.subheader("📈 异常散点图")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    scatter_size = 30
    
    ax1.scatter(normal_df.index, normal_df['orderAmount'], 
                color='blue', alpha=0.5, s=scatter_size, label='正常订单')
    ax1.scatter(anomaly_df.index, anomaly_df['orderAmount'], 
                color='red', alpha=0.8, s=scatter_size, label='异常订单')
    
    ax1.axhline(y=thresholds['large_order_threshold'], color='red', linestyle='--', 
                label=f'大额阈值: ¥{thresholds["large_order_threshold"]:.2f}')
    
    ax1.set_xlabel('订单索引', fontsize=12)
    ax1.set_ylabel('订单金额 (元)', fontsize=12)
    ax1.set_title('订单金额分布与异常检测', fontsize=14, color='red')
    ax1.legend(loc='best')
    ax1.grid(alpha=0.3)
    
    discount_normal = normal_df[normal_df['discount'].between(0.5, 1.0, inclusive='both')]
    discount_anomaly = anomaly_df[anomaly_df['is_abnormal_discount'] == True]
    
    ax2.scatter(discount_normal.index, discount_normal['discount'], 
                color='green', alpha=0.5, s=scatter_size, label='正常折扣')
    ax2.scatter(discount_anomaly.index, discount_anomaly['discount'], 
                color='orange', alpha=0.8, s=scatter_size, label='异常折扣')
    
    ax2.axhline(y=0.5, color='red', linestyle='--', label='折扣下限: 50%')
    ax2.axhline(y=1.0, color='red', linestyle='--', label='折扣上限: 100%')
    
    ax2.set_xlabel('订单索引', fontsize=12)
    ax2.set_ylabel('折扣率', fontsize=12)
    ax2.set_title('折扣率分布与异常检测', fontsize=14, color='red')
    ax2.legend(loc='best')
    ax2.grid(alpha=0.3)
    ax2.set_ylim(bottom=0, top=1.2)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📉 交易波动预警图表")
    
    df_anomaly['hour'] = df_anomaly['orderTime'].dt.hour
    
    hourly_stats = df_anomaly.groupby('hour').agg({
        'orderID': 'count',
        'is_anomaly': 'sum'
    }).reset_index()
    hourly_stats.columns = ['小时', '订单数', '异常订单数']
    hourly_stats['异常率'] = hourly_stats['异常订单数'] / hourly_stats['订单数']
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    ax1.plot(hourly_stats['小时'], hourly_stats['订单数'], 
             color='blue', marker='o', linewidth=2, label='总订单数')
    ax1.plot(hourly_stats['小时'], hourly_stats['异常订单数'], 
             color='red', marker='s', linewidth=2, label='异常订单数')
    
    ax1.set_xlabel('小时', fontsize=12)
    ax1.set_ylabel('订单数', fontsize=12)
    ax1.set_title('各时段订单数与异常订单数', fontsize=14, color='red')
    ax1.set_xticks(range(24))
    ax1.legend(loc='best')
    ax1.grid(alpha=0.3)
    
    threshold_pct = 0.1
    ax2.bar(hourly_stats['小时'], hourly_stats['异常率'] * 100, 
            color=['red' if x > threshold_pct else 'orange' for x in hourly_stats['异常率']], 
            alpha=0.7)
    ax2.axhline(y=threshold_pct * 100, color='red', linestyle='--', 
                label=f'预警阈值: {threshold_pct*100}%')
    
    ax2.set_xlabel('小时', fontsize=12)
    ax2.set_ylabel('异常率 (%)', fontsize=12)
    ax2.set_title('各时段异常率分布', fontsize=14, color='red')
    ax2.set_xticks(range(24))
    ax2.legend(loc='best')
    ax2.grid(alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    high_anomaly_hours = hourly_stats[hourly_stats['异常率'] > threshold_pct]
    if not high_anomaly_hours.empty:
        st.warning(f"⚠️ 发现 {len(high_anomaly_hours)} 个时段异常率超过预警阈值 ({threshold_pct*100}%)")
        for idx, row in high_anomaly_hours.iterrows():
            st.write(f"• {int(row['小时'])}时: 异常率 {row['异常率']:.2%} (共{int(row['订单数'])}单，{int(row['异常订单数'])}单异常)")
    
    st.markdown("---")
    
    st.subheader("📋 异常订单详情表格")
    
    if not anomaly_df.empty:
        display_anomaly = anomaly_df.copy()
        
        def get_anomaly_explanation(row):
            explanations = []
            
            if row['is_large_order']:
                explanations.append(f"【大额订单】金额¥{row['orderAmount']:.2f}，超过阈值¥{thresholds['large_order_threshold']:.2f}")
            
            if row['is_high_freq']:
                explanations.append(f"【高频下单】该用户下单次数超过阈值{thresholds['high_freq_threshold']:.1f}次")
            
            if row['is_abnormal_discount']:
                discount = row['discount'] * 100
                if discount < 50:
                    explanations.append(f"【异常折扣】折扣率{discount:.1f}%，低于50%阈值")
                else:
                    explanations.append(f"【异常折扣】折扣率{discount:.1f}%，超过100%阈值")
            
            if row['is_abnormal_paytime']:
                interval = row['payinterval']
                if interval < 2:
                    explanations.append(f"【支付过快】支付间隔{interval:.1f}秒，低于2秒阈值")
                else:
                    explanations.append(f"【支付过慢】支付间隔{interval/60:.1f}分钟，超过30分钟阈值")
            
            return '；'.join(explanations)
        
        display_anomaly['异常原因说明'] = display_anomaly.apply(get_anomaly_explanation, axis=1)
        
        display_cols = ['orderID', 'userID', 'goodsID', 'orderAmount', 'payment', 
                        'discount', 'chanelID', 'platformType', 'orderTime', 
                        'anomaly_types', '异常原因说明']
        
        display_df = display_anomaly[display_cols].copy()
        display_df['orderAmount'] = display_df['orderAmount'].apply(lambda x: f"¥{x:,.2f}")
        display_df['payment'] = display_df['payment'].apply(lambda x: f"¥{x:,.2f}")
        display_df['discount'] = (display_df['discount'] * 100).apply(lambda x: f"{x:.1f}%")
        
        display_df.columns = [
            '订单编号', '用户编号', '商品编号', '订单金额', '支付金额',
            '折扣率', '渠道编号', '平台类型', '下单时间',
            '异常类型', '异常原因说明'
        ]
        
        display_df = display_df.reset_index(drop=True)
        display_df.index += 1
        
        st.dataframe(display_df)
        
        st.markdown("---")
        
        st.subheader("💡 异常分析总结与建议")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📊 异常类型分布:**")
            
            anomaly_type_counts = {
                '大额订单': len(df_anomaly[df_anomaly['is_large_order'] == True]),
                '高频下单': len(df_anomaly[df_anomaly['is_high_freq'] == True]),
                '异常折扣': len(df_anomaly[df_anomaly['is_abnormal_discount'] == True]),
                '异常支付时间': len(df_anomaly[df_anomaly['is_abnormal_paytime'] == True])
            }
            
            for anomaly_type, count in anomaly_type_counts.items():
                if count > 0:
                    pct = count / len(df) * 100
                    st.info(f"{anomaly_type}: {count} 单 ({pct:.2f}%)")
        
        with col2:
            st.markdown("**🛡️ 风控建议:**")
            
            if len(anomaly_df) > len(df) * 0.05:
                st.error("⚠️ 异常订单比例较高，建议加强风控措施！")
                st.markdown("""
                **建议措施:**
                1. 对大额订单进行人工审核
                2. 对高频用户进行风控拦截
                3. 检查折扣系统是否存在漏洞
                4. 优化支付时间检测逻辑
                5. 建立实时预警机制
                """)
            else:
                st.success("✅ 异常订单比例在正常范围内")
                st.markdown("""
                **建议措施:**
                1. 持续监控异常趋势
                2. 定期更新检测阈值
                3. 优化异常检测算法
                """)
    else:
        st.success("✅ 未检测到异常订单")
