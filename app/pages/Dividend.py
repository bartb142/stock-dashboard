import pandas as pd
import streamlit as st
import util

THIS_YEAR = util.this_year()

# Initialize session state for file uploader key to allow resetting it
if 'uploader_key' not in st.session_state:
    st.session_state.uploader_key = 0

# Upload File
uploaded_file = st.file_uploader(
    "Choose a file (Full data)", 
    type=['csv'], 
    key=f"uploader_{st.session_state.uploader_key}"
)

if uploaded_file is not None:
    encodings = ['utf-8-sig', 'cp932', 'shift_jis']
    df = None
    for encoding in encodings:
        try:
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding=encoding)
            break
        except UnicodeDecodeError:
            continue

    if df is not None:
        df = df.rename(columns={'入金日(受渡日)': '入金日'})
        df.to_csv('data/stock_dividend.csv', index=False, encoding='utf-8')
        # Reset the file uploader by changing its key
        st.session_state.uploader_key += 1
        st.rerun()
    else:
        st.error("Failed to decode the CSV file. Please make sure the file is in UTF-8 or Shift_JIS/CP932 encoding.")



"""
# Dividend Dashboard
"""
if util.checkFile('data/stock_dividend.csv'):
    df = util.load_stock_dividend()
    total_dividend = util.get_total_dividend()
    this_year_dividend = util.get_this_year_dividend()
    annual_dividend = df[['year','dividend']].groupby('year',as_index=False).sum()

    col1,col2 = st.columns(2)
    with col1:
        st.metric(label="Total Dividend", value=f'¥{format(total_dividend,',')}', delta=f'¥{format(this_year_dividend,',')} ({THIS_YEAR}-now)')
        
        """
        ### Dividend Received By Stock
        """
        year_filter = st.multiselect(
            label='Year filter:',
            options=df['year'].unique(),
            default=df['year'].max()
        )
        filtered_df = df.query('year == @year_filter')
        tab_stock, tab_stock_month = st.tabs(["By Stock", "By Stock & Month"])
        with tab_stock:
            dividend_by_stock_df = filtered_df.groupby(by=['銘柄コード', '銘柄'])['dividend'].sum().sort_values(ascending=False)
            st.dataframe(
                dividend_by_stock_df,
                column_config={'銘柄コード': st.column_config.NumberColumn(format='%d')},
            )
        with tab_stock_month:
            dividend_by_code_df = filtered_df.groupby(by=['銘柄コード', '銘柄', 'month'])['dividend'].sum().sort_values(ascending=False)
            st.dataframe(
                dividend_by_code_df,
                column_config={'銘柄コード': st.column_config.NumberColumn(format='%d')},
            )
    with col2:
        st.bar_chart(annual_dividend, x='year',y='dividend',height=550)
    
    """
    ### Monthly Dividend
    """
    md_filter = st.multiselect(
            label='Year:',
            options=df['year'].unique(),
            default=df['year'].max()
    )
    monthly_dividend = df[['year','month','dividend']].query('year == @md_filter').groupby('month',as_index=False).sum()
    st.bar_chart(monthly_dividend, x='month',y='dividend')
    """
    ### Dividend Records
    """
    st.dataframe(df, hide_index=True,
                    column_config={
                        '入金日': st.column_config.DateColumn(
                            format='YYYY-MM-DD'
                        ),
                        '銘柄コード': st.column_config.NumberColumn(
                            format='%d'
                        ),
                        'year': st.column_config.NumberColumn(
                            format='%d'
                        )
                    }
        )

else:
    st.write('No Data.')
