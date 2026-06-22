import requests
import streamlit as st


def get_first_available(data, keys, default="Not provided"):
    """
    Return the first key that exists in the API response.
    This preserves False values.
    """
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return default


st.set_page_config(
    page_title="ServiceOps Agent Demo",
    layout="centered"
)

st.title("ServiceOps Agent")
st.caption("AI customer-support and business operations assistant")

api_base_url = st.sidebar.text_input(
    "FastAPI URL",
    value="http://127.0.0.1:8000"
)

business_id = st.sidebar.number_input(
    "Business ID",
    min_value=1,
    value=1,
    step=1
)

st.sidebar.write("Demo business: Fiaz Driving School")

page = st.sidebar.radio(
    "Choose page",
    [
        "Customer Demo",
        "Admin Dashboard"
    ]
)

if page == "Customer Demo":
    st.subheader("Customer Support Demo")

    st.write(
        "Ask a customer question. The assistant will answer from active FAQs "
        "or the business profile. If it is unsure, it should send the question "
        "for human review."
    )

    customer_name = st.text_input(
        "Customer name",
        value="Sara"
    )

    customer_contact = st.text_input(
        "Customer contact",
        value="sara@example.com"
    )

    message = st.text_area(
        "Customer question",
        value="Do you have a 10-hour package?",
        height=120
    )

    if st.button("Ask ServiceOps Agent"):
        if not message.strip():
            st.warning("Please enter a customer question.")
        else:
            endpoint = f"{api_base_url}/businesses/{business_id}/agent/respond"

            payload = {
                "customer_name": customer_name,
                "customer_contact": customer_contact,
                "message": message
            }

            try:
                response = requests.post(endpoint, json=payload, timeout=10)

                if response.status_code == 200:
                    data = response.json()

                    st.success("Agent response received")

                    st.markdown("### Response")
                    st.write(
                        data.get(
                            "agent_response",
                            "No agent_response field found."
                        )
                    )

                    st.markdown("### Response details")

                    confidence_score = data.get("confidence_score", "N/A")
                    response_source = data.get("response_source", "N/A")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            label="Confidence score",
                            value=confidence_score
                        )

                    with col2:
                        st.metric(
                            label="Response source",
                            value=response_source
                        )

                    matched_faq_id = data.get("matched_faq_id")

                    if matched_faq_id is not None:
                        st.info(f"Matched FAQ ID: {matched_faq_id}")
                    else:
                        st.info("Matched FAQ ID: None")

                    human_review_status = get_first_available(
                        data,
                        [
                            "needs_human_review",
                            "human_handoff_required",
                            "human_handoff_status",
                            "needs_human_handoff"
                        ],
                        default="Not provided"
                    )

                    st.write("Human review status:", human_review_status)

                    with st.expander("Show raw API response"):
                        st.json(data)

                else:
                    st.error(
                        f"Request failed with status code {response.status_code}"
                    )
                    st.text(response.text)

            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to FastAPI. Make sure the backend is "
                    "running at http://127.0.0.1:8000"
                )

            except requests.exceptions.Timeout:
                st.error("The request timed out.")

            except Exception as e:
                st.error(f"Unexpected error: {e}")


elif page == "Admin Dashboard":
    st.subheader("Admin Dashboard")

    st.write(
        "This dashboard summarizes FAQs, conversations, and unresolved customer "
        "questions for the selected business."
    )

    if st.button("Load dashboard summary"):
        endpoint = f"{api_base_url}/businesses/{business_id}/dashboard/summary"

        try:
            response = requests.get(endpoint, timeout=10)

            if response.status_code == 200:
                data = response.json()

                business_name = data.get("business_name", "Unknown business")

                st.success(f"Dashboard loaded for {business_name}")

                st.markdown("### FAQ Summary")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Total FAQs",
                        data.get("total_faqs", "N/A")
                    )

                with col2:
                    st.metric(
                        "Active FAQs",
                        data.get("active_faqs", "N/A")
                    )

                with col3:
                    st.metric(
                        "Inactive FAQs",
                        data.get("inactive_faqs", "N/A")
                    )

                st.markdown("### Conversation Summary")

                col4, col5 = st.columns(2)

                with col4:
                    st.metric(
                        "Total conversations",
                        data.get("total_conversations", "N/A")
                    )

                with col5:
                    st.metric(
                        "Answered conversations",
                        data.get("answered_conversations", "N/A")
                    )

                col6, col7 = st.columns(2)

                with col6:
                    st.metric(
                        "Needs human review",
                        data.get("needs_human_review", "N/A")
                    )

                with col7:
                    st.metric(
                        "Resolved as FAQ",
                        data.get("resolved_as_faq", "N/A")
                    )

                with st.expander("Show raw dashboard API response"):
                    st.json(data)

            else:
                st.error(
                    f"Request failed with status code {response.status_code}"
                )
                st.text(response.text)

        except requests.exceptions.ConnectionError:
            st.error(
                "Could not connect to FastAPI. Make sure the backend is "
                "running at http://127.0.0.1:8000"
            )

        except requests.exceptions.Timeout:
            st.error("The request timed out.")

        except Exception as e:
            st.error(f"Unexpected error: {e}")