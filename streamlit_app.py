# Import python packages
import streamlit as st
from snowflake.snowpark.functions import col
import requests  
import pandas as pd

#st.text(smoothiefroot_response)


## st.write("API response status:", smoothiefroot_response.status_code)
# --------------------------------------------------
# APP TITLE
# --------------------------------------------------

st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write(
    """Choose the fruits you want in your custom Smoothie!"""
)

# --------------------------------------------------
# NAME ON SMOOTHIE
# --------------------------------------------------

name_on_order = st.text_input(
    'Name on Smoothie:'
)

st.write(
    'The name on your Smoothie will be:',
    name_on_order
)

# --------------------------------------------------
# GET ACTIVE SNOWFLAKE SESSION
# --------------------------------------------------
cnx=st.connection("snowflake")
session = cnx.session()

# --------------------------------------------------
# RETRIEVE FRUIT OPTIONS FROM SNOWFLAKE
# --------------------------------------------------

my_dataframe = session.table(
    "SMOOTHIES.PUBLIC.FRUIT_OPTIONS"
).select(
    col("FRUIT_NAME"),
    col("SEARCH_ON")
)

fruit_df = my_dataframe.to_pandas()
fruit_options = fruit_df["FRUIT_NAME"].tolist()
fruit_search_mapping = dict(zip(fruit_df["FRUIT_NAME"], fruit_df["SEARCH_ON"]))
st.dataframe(data=my_dataframe, use_container_width=True)
st.stop()    

# Convert Snowpark DataFrame to Pandas DataFrame
pd_df = my_dataframe.to_pandas()
st.dataframe(data=pd_df, use_container_width=True)
st.stop()

# Convert Snowflake dataframe into a Python list
##fruit_options = my_dataframe.to_pandas()["FRUIT_NAME"].tolist()

# --------------------------------------------------
# ALLOW USERS TO SELECT UP TO 5 INGREDIENTS
# --------------------------------------------------

ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    fruit_options,
    max_selections=5
)

# --------------------------------------------------
# PROCESS SELECTED INGREDIENTS
# --------------------------------------------------

if ingredients_list:

    # Convert selected fruits into a string
    ingredients_string = ''

    # Loop through selected fruits
    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '
        
        search_on=pd_df.loc[pd_df['FRUIT_NAME'] == fruit_chosen, 'SEARCH_ON'].iloc[0]
        st.write('The search value for ', fruit_chosen,' is ', search_on, '.')
        
        st.subheader(fruit_chosen + ' Nutrition Information')
        #smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/watermelon")
        smoothiefroot_response = requests.get("https://my.smoothiefroot.com/api/fruit/"+ fruit_chosen)
        sf_df = st.dataframe(data=smoothiefroot_response.json(), use_container_width=True)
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

    time_to_insert = st.button(
        'Submit Order'
    )

    # --------------------------------------------------
    # EXECUTE INSERT WHEN BUTTON IS CLICKED
    # --------------------------------------------------

    if time_to_insert:

        # Validate customer name
        if not name_on_order.strip():

            st.warning(
                'Please enter a name for your smoothie.'
            )

        else:

            try:

                # Insert smoothie order into Snowflake
                session.sql(
                    my_insert_stmt,
                    params=[
                        ingredients_string.strip(),
                        name_on_order.strip()
                    ]
                ).collect()

                # Display success message
                st.success(
                    f'Your Smoothie is ordered, {name_on_order}!',
                    icon="✅"
                )

            except Exception as e:

                # Display error message
                st.error(
                    f'Error submitting order: {e}'
                )
