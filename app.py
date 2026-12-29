from data_utils import (    records_to_dataframe,
                         get_consumption_summary,
                         get_category_distribution, records_to_csv,
                        )
import streamlit as st

from billing import calculate_bill, get_category
from database import add_record, get_all_records, initialize_database, search_records , delete_record_by_customer_id

st.set_page_config(
    page_title="Electricity Billing & Consumption Analysis ",
    page_icon="⚡",
    layout="wide",
)

# Create the SQLite table automatically when the app starts.
initialize_database()

st.title("⚡ Electricity Billing & Consumption Analysis System by Atanu")
st.caption(
    "Slab rates: 0–100 @ Rs. 5 | 101–200 @ Rs. 7 | 200+ @ Rs. 10 "
    "| Meter Charge: Rs. 50"
)

tab_add, tab_records, tab_analysis, tab_search = st.tabs([
    "1. Add Customer & Bill",
    "2. All Records",
    "3. Consumption Analysis",
    "4. Search Bill Report",
])

with tab_add:
    st.subheader("Add New Customer Bill")

    with st.form("add_customer_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        cust_id = col1.text_input("Customer ID").strip()
        name = col2.text_input("Customer Name").strip()

        col3, col4 = st.columns(2)
        prev_unit = col3.number_input(
            "Previous Meter Reading", min_value=0.0, step=1.0
        )
        curr_unit = col4.number_input(
            "Current Meter Reading", min_value=0.0, step=1.0
        )

        submitted = st.form_submit_button("Save & Calculate Bill")

    if submitted:
        if not cust_id or not name:
            st.error("Customer ID and Customer Name are required.")
        elif curr_unit < prev_unit:
            st.error("Current reading cannot be less than previous reading.")
        else:
            used_units = round(curr_unit - prev_unit, 2)
            bill_amount = calculate_bill(used_units)
            category = get_category(used_units)

            record = {
                "id": cust_id,
                "name": name,
                "prev_unit": prev_unit,
                "curr_unit": curr_unit,
                "used_units": used_units,
                "bill": bill_amount,
                "category": category,
            }

            try:
                record_id = add_record(record)
                st.success(
                    f"Bill saved permanently! Record #{record_id} | "
                    f"Units consumed: {used_units} | Total bill: Rs. {bill_amount:.2f}"
                )
            except Exception as error:
                st.error(f"Could not save the record: {error}")

with tab_records:
    st.subheader("All Customer Billing Records")
    customers = get_all_records()

    if not customers:
        st.info("No customer records found.")
    else:
        st.dataframe(records_to_dataframe(customers), use_container_width=True, hide_index=True)
        st.download_button(
            "Download records as CSV",
            data=records_to_csv(customers),
            file_name="electricity_billing_records.csv",
            mime="text/csv",
        )
    # for customer in customers:
    #     record_id = customer["Record ID"]

    #     col1, col2 = st.columns([5, 1])

    #     col1.write(
    #         f"{customer['Customer Name']} "
    #         f"({customer['Customer ID']})"
    #     )

    #     if col2.button("Delete", key=f"delete_{record_id}"):
    #         delete_record(record_id)
    #         st.success("Record deleted successfully!")
    #         st.rerun()

    tab_delete = st.tabs(["Delete Record"])[0]

    with tab_delete:
        st.subheader("Delete Customer Record")

        customer_id = st.text_input("Enter Customer ID")

        if st.button("Search Customer"):
            records = search_records(customer_id)

            if records:
                st.session_state.delete_results = records
            else:
                st.session_state.delete_results = []
                st.warning("Customer not found.")

        if "delete_results" in st.session_state:
            for record in st.session_state.delete_results:
                st.write(f"Customer: {record['Customer Name']}")
                st.write(f"Customer ID: {record['Customer ID']}")
                st.write(f"Units: {record['Units Consumed']}")
                st.write(f"Bill: Rs. {record['Bill (Rs.)']}")

                if st.button(
                    "Delete Record",
                    key=f"delete_{record['Record ID']}"
                ):
                    deleted = delete_record_by_customer_id(
                        record["Customer ID"]
                    )

                    if deleted:
                        st.success("Customer record deleted successfully!")
                        st.session_state.delete_results = []
                        st.rerun()
                    else:
                        st.error("Unable to delete record.")

with tab_analysis:
    st.subheader("Consumption Analysis")
    customers = get_all_records()

    if not customers:
        st.info("No data available for analysis.")
    else:
        df = records_to_dataframe(customers)
        summary = get_consumption_summary(df)
        total_units = summary["total_units"]
        total_bill = summary["total_revenue"]
        avg_units = summary["average_units"]
        highest = summary["highest"]
        lowest = summary["lowest"]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Bills", len(df))
        m2.metric("Total Units", f"{total_units:.2f}")
        m3.metric("Average Consumption", f"{avg_units:.2f} Units")
        m4.metric("Total Revenue", f"Rs. {total_bill:.2f}")

        st.markdown("#### Consumption Highlights")
        c1, c2 = st.columns(2)
        c1.info(
            f"**Highest consumption:** {highest['Customer Name']} "
            f"({highest['Units Consumed']} units)"
        )
        c2.info(
            f"**Lowest consumption:** {lowest['Customer Name']} "
            f"({lowest['Units Consumed']} units)"
        )

        st.markdown("#### Category Distribution")
        category_counts = get_category_distribution(df)
        st.bar_chart(category_counts)

with tab_search:
    st.subheader("Search Bill Report")
    search_term = st.text_input("Enter Customer ID or Customer Name")

    if search_term.strip():
        results = search_records(search_term)
        if results:
            st.dataframe(records_to_dataframe(results), use_container_width=True, hide_index=True)
        else:
            st.warning("No matching billing records found.")
    else:
        st.info("Enter a customer ID or name to search billing records.")
