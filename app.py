import streamlit as st
import pandas as pd
import plotly.express as px
import io
st.set_page_config(
    page_title="AI Data Analyst Chatbot",
    page_icon="📊",
    layout="wide"
)
st.set_page_config(page_title="AI Data Analyst", page_icon="📊", layout="wide")
st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    h1 {
        color: #17365d;
        font-weight: bold;
    }

    h2, h3 {
        color: #24527a;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e0e6ed;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }

    div[data-testid="stMetricValue"] {
        color: #17365d;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 AI Data Analyst Chatbot")
st.caption("Your Smart Business Intelligence & Sales Analytics Dashboard")
st.divider()
st.write("Upload your dataset and start analyzing your data.")

uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

if uploaded_file is None:
    st.info("Please upload a CSV or Excel file to begin your analysis.")
else:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
            df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
            
            
        else:
            df = pd.read_excel(uploaded_file)
            

        st.success("Dataset uploaded successfully!")
        st.subheader("Dataset Preview")
        st.dataframe(df.head())

        

        
        
        st.subheader("Data Summary")
        st.write(df.describe(include="all"))
        st.subheader("Column Names")
        st.write(list(df.columns))

        st.subheader("Data Visualization")
        # Convert numeric columns
        for col in ["Quantity", "Price"]:
         if col in df.columns:
          df[col] = pd.to_numeric(df[col], errors="coerce")

    

# Convert numeric columns
        for col in ["Quantity", "Price"]:
         if col in df.columns:
          df[col] = pd.to_numeric(df[col], errors="coerce")

        
        

        numeric_columns = df.select_dtypes(include="number").columns.tolist()

        if numeric_columns:
          selected_column = st.selectbox(
           "Choose a column",
           numeric_columns
        )

          fig = px.histogram(
            df,
            x=selected_column,
            title=f"Analysis of {selected_column}"
        )

          st.plotly_chart(
           fig,
           use_container_width=True,
           key="numeric_histogram"
        )
        else:
         st.info("No numeric columns are available for a histogram.")

        st.subheader("📊 Sales Analytics")
        required_columns = {"Product", "Quantity", "Price", "Region"}

        if required_columns.issubset(df.columns):
            selected_region = st.selectbox(
            "Select Region",
            ["All Regions"] + sorted(df["Region"].dropna().unique().tolist())
        )
            df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
            df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
            df["Revenue"] = df["Quantity"] * df["Price"]

            st.subheader("Date Analysis")

            st.subheader("Monthly Sales Trend")

            monthly_sales = df.groupby(
             df["OrderDate"].dt.to_period("M")
             )["Revenue"].sum().reset_index()

            monthly_sales["Month"] = monthly_sales["OrderDate"].astype(str)

            fig = px.line(
    monthly_sales,
    x="Month",
    y="Revenue",
    title="Monthly Revenue Trend",
    markers=True
)

            st.plotly_chart(
    fig,
    use_container_width=True,
    key="monthly_sales_trend"
)
            
            st.subheader("Daily Sales Trend")

            daily_sales = df.groupby(
    df["OrderDate"].dt.date
)["Revenue"].sum().reset_index()

            fig_daily = px.bar(
    daily_sales,
    x="OrderDate",
    y="Revenue",
    title="Daily Revenue"
)

            st.plotly_chart(
    fig_daily,
    use_container_width=True,
    key="daily_sales_trend"
)

            min_date = df["OrderDate"].min().date()
            max_date = df["OrderDate"].max().date()

            start_date = st.date_input("Start Date", min_date)
            end_date = st.date_input("End Date", max_date)

            filtered_df = df[
             (df["OrderDate"].dt.date >= start_date) &
             (df["OrderDate"].dt.date <= end_date)
]

            st.write("Orders in selected date range:", len(filtered_df))

            st.write("Revenue in selected date range: ₹", 
             (filtered_df["Quantity"] * filtered_df["Price"]).sum())

            if selected_region != "All Regions":
             df = df[df["Region"] == selected_region]
            df = df.dropna(subset=["Product", "Region", "Quantity", "Price"])

            total_revenue = df["Revenue"].sum()
            total_quantity = df["Quantity"].sum()
            average_price = df["Price"].mean()

            st.subheader("Business Overview")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
            col2.metric("Products Sold", int(total_quantity))
            col3.metric("Average Price", f"₹{average_price:,.2f}")
            col4.metric("Total Orders", len(df))

            st.subheader("Revenue by Product")
            product_sales = df.groupby("Product")["Revenue"].sum()
            st.bar_chart(product_sales)

            st.subheader("🏆 Top 3 Revenue Products")

            top_products = product_sales.sort_values(ascending=False).head(3)

            st.bar_chart(top_products)

            st.write("Top 3 products by revenue:")

            st.dataframe(top_products.reset_index())

            st.subheader("🥇 Product Performance Ranking")

            product_ranking = product_sales.sort_values(ascending=False)

            ranking_df = product_ranking.reset_index()
            ranking_df.index = ranking_df.index + 1
            ranking_df.index.name = "Rank"

            st.dataframe(ranking_df)

            st.subheader("Revenue by Region")
            region_sales = df.groupby("Region")["Revenue"].sum()
            st.bar_chart(region_sales)

            st.subheader("🌍 Region Performance Ranking")

            region_ranking = region_sales.sort_values(ascending=False)

            region_ranking_df = region_ranking.reset_index()
            region_ranking_df.index = region_ranking_df.index + 1
            region_ranking_df.index.name = "Rank"

            st.dataframe(region_ranking_df)

            if not product_sales.empty and not region_sales.empty:
                best_product = product_sales.idxmax()
                worst_product = product_sales.idxmin()
                best_region = region_sales.idxmax()

                st.subheader("💡 Automatic Business Insights")
                st.success(f"🏆 Best Performing Product: {best_product}")
                st.warning(f"📉 Lowest Performing Product: {worst_product}")
                st.info(f"🌍 Best Performing Region: {best_region}")

                st.subheader("📌 Business Recommendations")
                st.write(f"1. Focus on increasing sales of {best_product}.")
                st.write(f"2. Consider promotional offers for {worst_product}.")
                st.write(f"3. Invest more marketing efforts in {best_region}.")

                if total_revenue != 0:
                    st.subheader("📊 Product Revenue Contribution")
                    product_contribution = (product_sales / total_revenue) * 100
                    st.bar_chart(product_contribution)
                    for product, percentage in product_contribution.items():
                        st.write(f"{product}: {percentage:.2f}% of total revenue")

                    st.subheader("🌍 Region Revenue Contribution")
                    region_contribution = (region_sales / total_revenue) * 100
                    st.bar_chart(region_contribution)
                    for region, percentage in region_contribution.items():
                        st.write(f"{region}: {percentage:.2f}% of total revenue")
                else:
                    st.info("Revenue contribution percentages cannot be calculated because total revenue is zero.")

                st.subheader("📥 Download Sales Report")
                report = pd.DataFrame({
                    "Metric": [
                        "Total Revenue",
                        "Total Products Sold",
                        "Average Price",
                        "Total Orders",
                        "Highest Revenue Product",
                        "Highest Revenue Region"
                    ],
                    "Value": [
                        total_revenue,
                        total_quantity,
                        average_price,
                        len(df),
                        best_product,
                        best_region
                    ]
                })
                csv_report = report.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download Sales Report",
                    data=csv_report,
                    file_name="sales_analysis_report.csv",
                    mime="text/csv"
                )

                st.subheader("Download Excel Sales Report")

                excel_buffer = io.BytesIO()

                product_summary = df.groupby("Product")["Revenue"].sum().reset_index()
                region_summary = df.groupby("Region")["Revenue"].sum().reset_index()

                with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:

                 df.to_excel(writer, sheet_name="Sales Data", index=False)
                product_summary.to_excel(writer, sheet_name="Product Summary", index=False)
                region_summary.to_excel(writer, sheet_name="Region Summary", index=False)

                st.download_button(
                 label="Download Excel Report",
                 data=excel_buffer.getvalue(),
                 file_name="Sales_Analysis_Report.xlsx",
                 mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

                st.divider()
                st.subheader("🤖 Ask Your Data Analyst Chatbot")
                question = st.text_input("Ask a question about your sales data:")

                if st.button("Get Answer"):
                    q = question.lower().strip()
                    if not q:
                        st.warning("Please type a question first.")
                    elif any(word in q for word in [
                        "total revenue", "how much money", "money did we earn",
                        "total sales", "total earnings", "revenue"
                    ]):
                        st.success(f"Total Revenue: ₹{total_revenue:,.2f}")
                    elif ("product" in q or "item" in q) and any(word in q for word in [
                        "highest", "top", "best", "most", "maximum"
                    ]):
                        st.success(f"Highest revenue product: {best_product}")
                    elif ("region" in q or "area" in q) and any(word in q for word in [
                        "highest", "best", "top", "most", "maximum", "performed"
                    ]):
                        st.success(f"Highest revenue region: {best_region}")
                    elif "products sold" in q or "total quantity" in q:
                        st.success(f"Total products sold: {total_quantity}")
                    elif any(word in q for word in [
                        "average price", "mean price", "average selling price", "typical price"
                    ]):
                        st.success(f"Average Price: ₹{average_price:,.2f}")
                    elif any(word in q for word in [
                        "orders", "order count", "transactions", "number of orders"
                    ]):
                        st.success(f"Total Orders: {len(df)}")
                    else:
                        st.warning("Sorry, I don't understand that question. Please try another question.")
            else:
                st.info("There is not enough sales data to calculate business insights.")
        else:
            missing_columns = sorted(required_columns - set(df.columns))
            st.warning(
                "Sales Analytics, report download, and chatbot require these columns: "
                "Product, Quantity, Price, and Region. "
                f"Missing columns: {', '.join(missing_columns)}"
            )

    except Exception as error:
        st.error(f"Unable to read or analyze this file: {error}")
        st.info("Please check that your file is a valid CSV or Excel file.")
