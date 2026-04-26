import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import get_product_sales

def render_product_page(df):
    st.title("📊 商品销售分析")
    st.markdown("---")
    
    product_sales = get_product_sales(df)
    
    if product_sales.empty:
        st.warning("没有商品销售数据")
        return
    
    st.subheader("📈 商品销售概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🛍️ 商品总数",
            value=f"{len(product_sales)}",
        )
    
    with col2:
        top_product = product_sales.iloc[0]['商品ID']
        top_sales = product_sales.iloc[0]['销量']
        st.metric(
            label="🏆 销量冠军",
            value=f"{top_product}",
            delta=f"{top_sales} 单"
        )
    
    with col3:
        top_revenue_product = product_sales.loc[product_sales['实际支付'].idxmax(), '商品ID']
        top_revenue = product_sales['实际支付'].max()
        st.metric(
            label="💰 销售额冠军",
            value=f"{top_revenue_product}",
            delta=f"¥{top_revenue:,.0f}"
        )
    
    with col4:
        avg_sales = product_sales['销量'].mean()
        st.metric(
            label="📊 平均单商品销量",
            value=f"{avg_sales:.1f}",
        )
    
    st.markdown("---")
    
    st.subheader("📊 商品销量/销售额排名")
    
    ranking_type = st.radio(
        "选择排名依据",
        ["按销量排名", "按销售额排名"],
        horizontal=True
    )
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        top_n = st.slider("显示Top N商品", min_value=5, max_value=20, value=10)
    
    if ranking_type == "按销量排名":
        sorted_df = product_sales.sort_values('销量', ascending=False).head(top_n)
        metric_col = '销量'
        title = f'Top {top_n} 销量商品'
        ylabel = '销量'
    else:
        sorted_df = product_sales.sort_values('实际支付', ascending=False).head(top_n)
        metric_col = '实际支付'
        title = f'Top {top_n} 销售额商品'
        ylabel = '销售额 (元)'
    
    with col2:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        colors = plt.cm.viridis_r(range(len(sorted_df)))
        bars = ax.barh(sorted_df['商品ID'][::-1], sorted_df[metric_col][::-1], 
                       color=colors, alpha=0.7)
        
        ax.set_xlabel(ylabel, fontsize=12)
        ax.set_ylabel('商品ID', fontsize=12)
        ax.set_title(title, fontsize=14, color='red')
        ax.grid(alpha=0.3, axis='x')
        
        for bar in bars:
            width = bar.get_width()
            if ranking_type == "按销量排名":
                ax.text(width, bar.get_y() + bar.get_height()/2,
                       f'{int(width)}',
                       ha='left', va='center')
            else:
                ax.text(width, bar.get_y() + bar.get_height()/2,
                       f'¥{width:,.0f}',
                       ha='left', va='center')
        
        st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("🔥 热销商品 vs 📉 滞销商品对比")
    
    col1, col2 = st.columns(2)
    
    sales_mean = product_sales['销量'].mean()
    hot_products = product_sales[product_sales['销量'] >= sales_mean * 1.2]
    cold_products = product_sales[product_sales['销量'] <= sales_mean * 0.5]
    
    with col1:
        st.markdown(f"**🔥 热销商品 (销量 ≥ {sales_mean*1.2:.1f})**")
        st.info(f"共 {len(hot_products)} 个热销商品")
        
        if not hot_products.empty:
            hot_display = hot_products.copy()
            hot_display['销量占比'] = hot_display['销量'] / hot_display['销量'].sum()
            hot_display['销售额占比'] = hot_display['实际支付'] / hot_display['实际支付'].sum()
            hot_display['销量占比'] = hot_display['销量占比'].apply(lambda x: f"{x:.2%}")
            hot_display['销售额占比'] = hot_display['销售额占比'].apply(lambda x: f"{x:.2%}")
            hot_display['实际支付'] = hot_display['实际支付'].apply(lambda x: f"¥{x:,.2f}")
            hot_display = hot_display[['商品ID', '销量', '销量占比', '实际支付', '销售额占比']]
            hot_display = hot_display.reset_index(drop=True)
            hot_display.index += 1
            
            st.dataframe(hot_display)
    
    with col2:
        st.markdown(f"**📉 滞销商品 (销量 ≤ {sales_mean*0.5:.1f})**")
        st.warning(f"共 {len(cold_products)} 个滞销商品")
        
        if not cold_products.empty:
            cold_display = cold_products.copy()
            cold_display['实际支付'] = cold_display['实际支付'].apply(lambda x: f"¥{x:,.2f}")
            cold_display = cold_display[['商品ID', '销量', '实际支付']]
            cold_display = cold_display.reset_index(drop=True)
            cold_display.index += 1
            
            st.dataframe(cold_display)
    
    st.markdown("---")
    
    st.subheader("📊 商品销售贡献占比")
    
    product_sales_sorted = product_sales.sort_values('实际支付', ascending=False)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    top_10 = product_sales_sorted.head(10)
    others_sales = product_sales_sorted['实际支付'].iloc[10:].sum()
    
    pie_labels = list(top_10['商品ID']) + ['其他']
    pie_values = list(top_10['实际支付']) + [others_sales]
    
    colors = plt.cm.Set3(range(len(pie_labels)))
    
    wedges, texts, autotexts = ax1.pie(
        pie_values,
        labels=pie_labels,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        textprops={'fontsize': 8}
    )
    ax1.set_title('商品销售额占比 (Top10+其他)', fontsize=14, color='red')
    ax1.axis('equal')
    
    product_sales_sorted['累计销售额'] = product_sales_sorted['实际支付'].cumsum()
    product_sales_sorted['累计占比'] = product_sales_sorted['累计销售额'] / product_sales_sorted['实际支付'].sum()
    
    ax2.plot(range(1, len(product_sales_sorted) + 1), 
             product_sales_sorted['累计占比'] * 100, 
             color='red', marker='o', linewidth=2)
    
    ax2.axhline(y=80, color='gray', linestyle='--', label='80%线')
    ax2.set_xlabel('商品排名', fontsize=12)
    ax2.set_ylabel('累计销售额占比 (%)', fontsize=12)
    ax2.set_title('帕累托分析 (80/20法则)', fontsize=14, color='red')
    ax2.legend(loc='lower right')
    ax2.grid(alpha=0.3)
    ax2.set_ylim(bottom=0, top=105)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📈 商品销售趋势图")
    
    df['month'] = df['orderTime'].dt.month
    
    monthly_product = df.groupby(['month', 'goodsID']).agg({
        'orderID': 'count'
    }).reset_index()
    monthly_product.columns = ['月份', '商品ID', '销量']
    
    top_5_products = product_sales.nlargest(5, '销量')['商品ID'].tolist()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = plt.cm.tab10(range(len(top_5_products)))
    markers = ['o', 's', '^', 'D', '*']
    
    for i, product in enumerate(top_5_products):
        product_data = monthly_product[monthly_product['商品ID'] == product]
        if not product_data.empty:
            ax.plot(product_data['月份'], product_data['销量'], 
                   label=f'商品 {product}', 
                   color=colors[i], 
                   marker=markers[i], 
                   linewidth=2)
    
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('销量', fontsize=12)
    ax.set_title('Top5商品月度销售趋势', fontsize=14, color='red')
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels([f'{i}月' for i in range(1, 13)])
    ax.legend(loc='best')
    ax.grid(alpha=0.3)
    
    st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("📋 商品销售数据明细")
    
    display_df = product_sales.copy()
    display_df['订单金额'] = display_df['订单金额'].apply(lambda x: f"¥{x:,.2f}")
    display_df['实际支付'] = display_df['实际支付'].apply(lambda x: f"¥{x:,.2f}")
    display_df = display_df.reset_index(drop=True)
    display_df.index += 1
    
    st.dataframe(display_df)
    
    st.markdown("---")
    
    st.subheader("💡 商品分析洞察")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**📊 商品结构分析:**")
        
        top_20_pct = int(len(product_sales) * 0.2)
        top_20_sales = product_sales.nlargest(top_20_pct, '实际支付')['实际支付'].sum()
        total_sales = product_sales['实际支付'].sum()
        top_20_contribution = top_20_sales / total_sales
        
        st.metric(
            label="Top 20%商品贡献",
            value=f"{top_20_contribution:.2%}",
            delta=f"80/20法则参考: 80%"
        )
        
        if top_20_contribution >= 0.7:
            st.success("✅ 商品集中度较高，符合帕累托法则")
        else:
            st.warning("⚠️ 商品集中度较低，可能需要优化商品结构")
    
    with col2:
        st.markdown("**🔥 热销商品建议:**")
        
        if not hot_products.empty:
            st.success(f"🏆 热销商品数量: {len(hot_products)}")
            st.markdown("""
            **运营建议:**
            • 确保热销商品库存充足
            • 为热销商品搭配推荐商品
            • 考虑捆绑销售提升客单价
            • 在首页/推荐位重点展示
            """)
        else:
            st.warning("暂无明显热销商品")
        
        if not cold_products.empty:
            st.warning(f"📉 滞销商品数量: {len(cold_products)}")
            st.markdown("""
            **运营建议:**
            • 分析滞销原因（价格？品类？质量？）
            • 考虑打折促销清库存
            • 优化商品描述和图片
            • 评估是否下架
            """)
