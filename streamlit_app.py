# Import Python packages
import streamlit as st
import requests
import pandas as pd

# --------------------------------------------------
# APP TITLE
# --------------------------------------------------

st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")

# --------------------------------------------------
# NAME ON SMOOTHIE
# --------------------------------------------------

name_on_order = st.text_input("Name on Smoothie:")

st.write(
    "The name on your Smoothie will be:",
    name_on_order
)

# --------------------------------------------------
# CONNECT TO SNOWFLAKE
# --------------------------------------------------

cnx = st.connection("snowflake")
session = cnx.session()

# --------------------------------------------------
# RETRIEVE FRUIT OPTIONS
# --------------------------------------------------

try:
    my_dataframe = session.sql("""
        SELECT FRUIT_NAME, SEARCH_ON
        FROM SMOOTHIES.PUBLIC.FRUIT_OPTIONS
        ORDER BY FRUIT_NAME
    """)

    pd_df = my_dataframe.to_pandas()

    fruit_options = pd_df["FRUIT_NAME"].tolist()

except Exception as e:
    st.error(f"Error retrieving fruit options: {e}")
    st.stop()

# --------------------------------------------------
# SELECT INGREDIENTS
# --------------------------------------------------

ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

# --------------------------------------------------
# PROCESS SELECTED INGREDIENTS
# --------------------------------------------------

if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:

        ingredients_string += fruit_chosen + " "

        # Find corresponding SEARCH_ON value
        search_on = pd_df.loc[
            pd_df["FRUIT_NAME"] == fruit_chosen,
            "SEARCH_ON"
        ].iloc[0]

        st.write(
            "The search value for",
            fruit_chosen,
            "is",
            search_on,
            "."
        )

        # ------------------------------------------
        # NUTRITION INFORMATION
        # ------------------------------------------

        st.subheader(
            fruit_chosen + " Nutrition Information"
        )

        try:
            # Call nutrition API using SEARCH_ON
            api_url = (
                "https://my.smoothiefroot.com/api/fruit/"
                + str(search_on)
            )

            smoothiefroot_response = requests.get(
                api_url,
                timeout=15
            )

            smoothiefroot_response.raise_for_status()

            nutrition_data = smoothiefroot_response.json()

            # Display nutrition information
            st.dataframe(
                pd.DataFrame([nutrition_data]),
                use_container_width=True
            )

        except requests.exceptions.RequestException as e:
            st.error(
                f"Unable to retrieve nutrition information "
                f"for {fruit_chosen}: {e}"
            )

        except ValueError:
            st.warning(
                f"Invalid nutrition API response for {fruit_chosen}."
            )

    # --------------------------------------------------
    # SQL INSERT STATEMENT
    # --------------------------------------------------

    my_insert_stmt = """
        INSERT INTO SMOOTHIES.PUBLIC.ORDERS
        (INGREDIENTS, NAME_ON_ORDER)
        VALUES (?, ?)
    """

    # --------------------------------------------------
    # SUBMIT ORDER BUTTON
    # --------------------------------------------------

    time_to_insert = st.button("Submit Order")

    # --------------------------------------------------
    # EXECUTE INSERT
    # --------------------------------------------------

    if time_to_insert:

        if not name_on_order.strip():

            st.warning(
                "Please enter a name for your smoothie."
            )

        else:

            try:
                session.sql(
                    my_insert_stmt,
                    params=[
                        ingredients_string.strip(),
                        name_on_order.strip()
                    ]
                ).collect()

                st.success(
                    f"Your Smoothie is ordered, {name_on_order}!",
                    icon="✅"
                )

            except Exception as e:

                st.error(
                    f"Error submitting order: {e}"
                )
