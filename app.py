import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Uber Analytics Dashboard", layout="wide")

# Load dataset
df = pd.read_csv("Uber data set.csv")

# Clean text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# Sidebar
with st.sidebar:
    selected = option_menu(
        "Uber Analytics",
        ["DataSet", "Overview", "Ride Analytics","Data Assistant"],
        icons=["table", "bar-chart", "graph-up","robot"],
        menu_icon="car-front",
        default_index=0
    )

# ===================== DATASET PAGE =====================
if selected == "DataSet":
    st.title("Data Explorer")
    st.divider()

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rows", df.shape[0])
    col2.metric("Total Columns", df.shape[1])
    col3.metric("Missing Values", df.isna().sum().sum())

    # Column Selection
    st.subheader("Select Columns")
    selected_col = st.multiselect("Select Columns", df.columns, default=df.columns)
    filtered_df = df[selected_col]

    st.divider()

    # Column Filter
    st.subheader("Filter Data")
    search_col = st.selectbox("Select Column", filtered_df.columns)
    values = filtered_df[search_col].dropna().unique()
    search_val = st.selectbox("Select Value", values)

    if search_val:
        filtered_df = filtered_df[
            filtered_df[search_col].astype(str).str.contains(str(search_val), case=False, na=False)
        ]

    # Row limit
    row_limit = st.slider("Rows to Display", 10, 500, 50)

    # Show table
    st.subheader("Dataset Table")
    st.dataframe(filtered_df.head(row_limit), use_container_width=True)

    # Download
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Data", csv, "Filtered_Data.csv", "text/csv")

# ===================== OVERVIEW PAGE =====================
elif selected == "Overview":
    st.title("Uber Overview Dashboard")
    st.divider()

    total_rides = len(df)
    total_revenue = df["Booking Value"].sum()
    avg_distance = df["Ride Distance"].mean()
    avg_rating = df["Customer Rating"].mean()

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total Rides", total_rides)
    kpi2.metric("Total Revenue", f"{total_revenue:,.0f}")
    kpi3.metric("Avg Distance", f"{avg_distance:.2f} km")
    kpi4.metric("Avg Rating", f"{avg_rating:.1f}")

    st.divider()

    # Revenue by Vehicle
    revenue = df.groupby("Vehicle Type", as_index=False)["Booking Value"].sum()
    fig = px.bar(revenue, x="Vehicle Type", y="Booking Value", color="Vehicle Type",
                 title="Revenue by Vehicle Type")
    st.plotly_chart(fig, use_container_width=True)

# ===================== RIDE ANALYTICS PAGE =====================
elif selected == "Ride Analytics":
    st.title("Ride Analytics Dashboard")
    st.divider()

    # 1 Ride Demand
    st.subheader("Ride Demand by Vehicle Type")
    ride_demand = df["Vehicle Type"].value_counts().reset_index(name="Total Bookings")
    fig1 = px.bar(ride_demand, x="Vehicle Type", y="Total Bookings", color="Vehicle Type")
    st.plotly_chart(fig1, use_container_width=True)

    # 2 Revenue by Vehicle
    st.subheader("Revenue by Vehicle Type")
    revenue = df.groupby("Vehicle Type", as_index=False)["Booking Value"].sum()
    fig2 = px.bar(revenue, y="Vehicle Type", x="Booking Value",
                  orientation="h", color="Vehicle Type")
    st.plotly_chart(fig2, use_container_width=True)

    # 3 Booking Status
    st.subheader("Booking Status Distribution")
    status = df["Booking Status"].value_counts().reset_index(name="Ride Count")
    fig = px.pie(status,names="Booking Status",values="Ride Count",hole=0.4,title="Booking Status Distribution")
    fig.update_traces(textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)

    # 4 Payment Method
    st.subheader("Payment Method Usage")
    payment = df["Payment Method"].value_counts().reset_index(name="Count")
    fig4 = px.pie(payment, names="Payment Method", values="Count")
    st.plotly_chart(fig4, use_container_width=True)

    # 5 Distance vs Booking Value
    st.subheader("Ride Distance vs Booking Value")
    fig5 = px.scatter(df, x="Ride Distance", y="Booking Value", color="Vehicle Type")
    st.plotly_chart(fig5, use_container_width=True)

    # 6 Customer Rating
    st.subheader("Customer Rating Distribution")
    fig6 = px.histogram(df, x="Customer Rating")
    st.plotly_chart(fig6, use_container_width=True)

    # 7 Cancellation Reasons
    st.subheader("Cancellation Reasons")
    cancel = df["Driver Cancellation Reason"].value_counts().reset_index(name="Count")
    fig7 = px.bar(cancel, y="Driver Cancellation Reason", x="Count", orientation="h")
    st.plotly_chart(fig7, use_container_width=True)

    # 8 Avg Distance by Vehicle
    st.subheader("Average Distance by Vehicle Type")
    avg_distance = df.groupby("Vehicle Type", as_index=False)["Ride Distance"].mean()
    fig8 = px.bar(avg_distance, x="Vehicle Type", y="Ride Distance", color="Vehicle Type")
    st.plotly_chart(fig8, use_container_width=True)

    # 9 Booking Value Distribution
    st.subheader("Booking Value Distribution")
    fig9 = px.histogram(df, x="Booking Value")
    st.plotly_chart(fig9, use_container_width=True)

    # 10 Operational Efficiency
    st.subheader("Operational Efficiency (CTAT vs VTAT)")
    fig10 = px.scatter(df, x="Avg CTAT", y="Avg VTAT", color="Vehicle Type")
    st.plotly_chart(fig10, use_container_width=True)

    # Sankey Diagram
    st.subheader("Ride Flow Analysis (Sankey)")
    flow = df.groupby(["Vehicle Type", "Booking Status"]).size().reset_index(name="Count")

    source_label = flow["Vehicle Type"].unique().tolist()
    target_label = flow["Booking Status"].unique().tolist()
    labels = source_label + target_label

    source = flow["Vehicle Type"].apply(lambda x: labels.index(x)).tolist()
    target = flow["Booking Status"].apply(lambda x: labels.index(x)).tolist()
    value = flow["Count"].tolist()

    fig11 = go.Figure(data=[go.Sankey(
        node=dict(label=labels),
        link=dict(source=source, target=target, value=value)
    )])

    st.plotly_chart(fig11, use_container_width=True)

    completed = df[df["Booking Status"] == "Completed"]
    # sunburst chart
    st.subheader("Revenue Hierarchy")
    fig12 = px.sunburst(completed, path=["Vehicle Type", "Payment Method"],
                       values="Booking Value",
                       color="Booking Value",
                       color_continuous_scale="Turbo")
    fig12.update_layout(height=500)
    st.plotly_chart(fig12)

    # treemap
    st.subheader("Revenue Distribution")
    fig13 = px.treemap(completed, path=["Vehicle Type", "Payment Method"],
                      values="Booking Value",
                      color="Booking Value",
                      color_continuous_scale="Blues")
    fig13.update_layout(margin=dict(t=20, l=0, r=0, b=0), height=420)
    st.plotly_chart(fig13)

    st.subheader("Customer Rating Spread")
    fig14 = px.box(completed, x="Vehicle Type", y="Customer Rating", color="Vehicle Type")
    fig14.update_layout(showlegend=True, height=420)
    st.plotly_chart(fig14)

if selected == "Data Assistant":
        st.title("🤖 Data Assistant")
        st.divider()

        st.write("Ask questions about the dataset and receive instant visual insights.")
        user_question = st.text_input("Ask Me Question")

        if user_question:
            q = user_question.lower()

            completed = df[df["Booking Status"] == 'Completed']

            # total rides
            if "total rides" in q:
                total = len(df)
                st.success(f"Total Rides in Dataset {total}")

                status = df["Booking Status"].value_counts()

                fig = px.bar(x=status.index,
                             y=status.values,
                             labels={"x": "Booking Status", "y": "Ride Count"},
                             title="Ride Distribution by status")
                st.plotly_chart(fig, use_container_width=True)

            # revenue analysis

            elif "revenue" in q:
                revenue = completed.groupby("Vehicle Type")["Booking Value"].sum()
                st.success(f"Total Revenue: {revenue.sum(): ,.2f}")

                fig = px.bar(x=revenue.index,
                             y=revenue.values,
                             title="Revenue by vehicle type",
                             labels={"x": "Vehicle Type", "y": "Revenue"})
                st.plotly_chart(fig)

            elif "vehicle" in q:
                vehicle = df["Vehicle Type"].value_counts()
                st.success(f"Most Used Vehicle : {vehicle.idxmax()}")

                fig = px.pie(names=vehicle.index, values=vehicle.values, title="Vehicle Usage Distribution")
                st.plotly_chart(fig)

            # payment analysis
            elif "payment" in q:
                payment = completed["Payment Method"].value_counts()
                fig = px.pie(
                    names=payment.index, values=payment.values,
                    title="Payment Method")

                st.plotly_chart(fig)

            # cancellation
            elif "cancel" in q:
                cancel = df["Booking Status"].value_counts()
                fig = px.bar(x=cancel.index, y=cancel.values,
                             title="Ride Status",
                             labels={"x": "Status", "y": "Ride Count"})
                st.plotly_chart(fig)
            # rating
            elif "rating" in q:
                fig = px.histogram(completed, x="Customer Rating", nbins=10, title="Customer Rating")
                st.plotly_chart(fig)
                st.success(f"Average Rating: {completed["Customer Rating"].mean() : , .2f}")

            # distance
            elif "distance" in q:
                fig = px.scatter(completed, x="Ride Distance",
                                 y="Booking Value",
                                 color="Vehicle Type",
                                 title="Ride Distance by Booking Value")
                st.plotly_chart(fig)

            else:
                st.warning(
                    "Question not recognized , Try something like, cancellation, distance, revenue, rating, vehicle etc")
                st.divider()