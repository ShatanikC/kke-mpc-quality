import gspread
from oauth2client.service_account import ServiceAccountCredentials
from google.oauth2.service_account import Credentials
import streamlit as st
import pandas as pd
from datetime import datetime
import time
from typing import Union,cast,Sequence
from zoneinfo import ZoneInfo
# from quality import *

st.set_page_config(layout='wide')
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)


if 'logged_in' not in st.session_state:
    st.session_state['logged_in']=False

def connect_to_gsheet(sheet,sheet_name='Sheet1'):
    scope = ["https://spreadsheets.google.com/feeds", 
             'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", 
             "https://www.googleapis.com/auth/drive"]
    creds_dict=st.secrets['account']
    credentials = Credentials.from_service_account_info(creds_dict, scopes=scope)
    client = gspread.authorize(credentials) # type: ignore
    spreadsheet = client.open(sheet).worksheet(sheet_name)  
    return spreadsheet  

def product_name(grade_name):
    kk_117={
        'APPEARANCE':'-',
        'SOLID CONTENT':'54-56',
        'VISCOSITY':'18-24 (SEC)',
        'PH':'8-9.5',
        'COLOUR':'-',
        'ROLLING BALL TACK TEST':'-'
    }
    abk_99={
        'APPEARANCE':'-',
        'SOLID CONTENT':'45+/-1',
        'VISCOSITY':'14-18 (SEC)',
        'PH':'6-7',
        'COLOUR':'-',
        'ROLLING BALL TACK TEST':'-'
    }
    abk_399={
        'APPEARANCE':'-',
        'SOLID CONTENT':'49.5-52.5',
        'VISCOSITY':'19-24 (SEC)',
        'PH':'6-7',
        'COLOUR':'-',
        'ROLLING BALL TACK TEST':'-'
    }
    abk_tp6={
        'APPEARANCE':'-',
        'SOLID CONTENT':'48-52',
        'VISCOSITY':'17-21 (SEC)',
        'PH':'8-10',
        'COLOUR':'-',
        'ROLLING BALL TACK TEST':'-'
    }
    kk_405={
        'APPEARANCE':'-',
        'SOLID CONTENT':'54-56',
        'VISCOSITY':'15-25 (SEC)',
        'PH':'4-6',
        'COLOUR':'-',
        'ROLLING BALL TACK TEST':'-'
    }
    grades={
        'KK-117':kk_117,
        'ABK-99':abk_99,
        'ABK-399':abk_399,
        'ABK-TP (6%)':abk_tp6,
        'KK-405':kk_405
    }
    return grades[grade_name]

def in_process_and_final_testing_report():
    sheet=connect_to_gsheet(sheet='Production',sheet_name='In Process and Final Testing Report')
    st.header('Final Testing Report')
    column=['Date','Grade Name','APPEARANCE','SOLID CONTENT','VISCOSITY','PH','COLOUR','ROLLING BALL TACK TEST']
    column_2=['NO. OF CONTAINER ( IN NO.)','TOTAL QTY IN CONTAINER ( IN KG)','REMARKS IN RESUDUAL QTY ( IN KG)']
    if 'in_process_and_final_testing_report_df' not in st.session_state:
        st.session_state.in_process_and_final_testing_report_df=pd.DataFrame([['']*len(column)],columns=column)
    if 'remarks_df' not in st.session_state:
        st.session_state.remarks_df=pd.DataFrame([['']*len(column_2)],columns=column_2)
    if 'step_3' not in st.session_state:
        st.session_state.step_3=0
    if st.session_state.step_3==0:
        val = st.session_state.in_process_and_final_testing_report_df.at[0, column[0]]
        if isinstance(val, str) or pd.isna(val) or val == "":
            val = datetime.now(ZoneInfo("Asia/Kolkata")).date()
            user_input = st.date_input(column[0], value=val, key=f"input_ipr_{0}")
            if st.button(f"Add {column[0]}", key=f"TN0_ft_{0}"):
                st.session_state.in_process_and_final_testing_report_df.at[0, column[0]] = user_input.isoformat()
                st.session_state.step_3+=1
    grade_name=st.selectbox('Please select the Grade',('KK-117','ABK-99','ABK-399','ABK-TP (6%)','KK-405'),placeholder='-',key=f'grade_name_{1}')
    if st.session_state.step_3==1:
        if st.button(f'Add {column[1]}',key=f'TN1_ft_{1}'):
            st.session_state.in_process_and_final_testing_report_df.at[0,column[1]]=grade_name
            st.session_state.step_3+=1
    grade=product_name(grade_name)
    for i in range(2,len(column)):    
        if st.session_state.step_3==i:
            st.metric(label=column[i],value=grade[column[i]])
            input=st.text_input(column[i],value=st.session_state.in_process_and_final_testing_report_df.at[0,column[i]])
            if st.button(f'Add {column[i]}',key=f'TN1_ft_{i}'):
                st.session_state.in_process_and_final_testing_report_df.at[0,column[i]]=input
                st.session_state.step_3+=1
    if st.session_state.step_3>=len(column):
        for i in range(len(column_2)):
            if st.session_state.step_3==(len(column)+i):
                input=st.text_input(column_2[i],value=st.session_state.remarks_df.at[0,column_2[i]])
                if st.button(f'Add {column_2[i]}',key=f'TN2_ft_{i}'):
                    st.session_state.remarks_df.at[0,column_2[i]]=input
                    st.session_state.step_3+=1
    if st.session_state.step_3>=(len(column)+len(column_2)):
        if st.button('submit',key='submit_ftr'):
            try:
                st.session_state.df=pd.concat([st.session_state.in_process_and_final_testing_report_df,st.session_state.remarks_df],axis=1)
                sheet.append_row(st.session_state.df.values.tolist()[0])
                time.sleep(2)
                st.success('Data has been submitted!')
            except:
                st.write('Error Observed')
    st.dataframe(st.session_state.in_process_and_final_testing_report_df)

def pre_operation_checksheet():
    st.header('Pre Operation Checksheet')
    sheet=connect_to_gsheet(sheet='Production',sheet_name='Pre-Operation Checksheet')
    column=['Date','Shift','Grade Number','CHECKED RAW MATERIAL','CHECKED D.M. WATER SAMPLE','CHARGE D.M. WATER',
            'CLOSE REACTOR  BOTTOM  VALVE','CLOSE MONOMER TANK BOTTOM & ROTAMETER VALVE','CHARGE COOLING TOWER CHEMICAL',
            'TAKE OFF THE BELT OF THE REACTOR AND LINK OFF ELECTRICAL CONNECTION FROM MAIN SWITCH WHEN IT CLEANS',
            'CHECK MONOMER TANK AFTER REACTION COMPLETE']
    if 'pre_operation_checksheet_df' not in st.session_state:
        st.session_state.pre_operation_checksheet_df=pd.DataFrame([['']*len(column)],columns=column)
    if 'step_4' not in st.session_state:
        st.session_state.step_4=0
    if st.session_state.step_4==0:
        val = st.session_state.pre_operation_checksheet_df.at[0, column[0]]
        if isinstance(val, str) or pd.isna(val) or val == "":
            val = datetime.now(ZoneInfo("Asia/Kolkata")).date()
            user_input = st.date_input(column[0], value=val, key=f"input_poc_{0}")
            if st.button(f"Add {column[0]}", key=f"TN0_oc_{0}"):
                st.session_state.pre_operation_checksheet_df.at[0, column[0]] = user_input.isoformat()
                st.session_state.step_4+=1
    if st.session_state.step_4==1:
        shift=st.selectbox('Please select a shift',('Day','Night'),placeholder='-',key='shift')
        if st.button(f'Add {column[1]}',key=f'TN1_oc_{1}'):
            st.session_state.pre_operation_checksheet_df.at[0,column[1]]=shift
            st.session_state.step_4+=1
    if st.session_state.step_4==2:
        grade_name=st.selectbox('Please select the Grade',('KK-117','ABK-99','ABK-399','ABK-TP (6%)','KK-405'),placeholder='-',key=f'grade_name_{2}')
        if st.button(f'Add {column[2]}',key=f'TN1_oc_{2}'):
            st.session_state.pre_operation_checksheet_df.at[0,column[2]]=grade_name
            st.session_state.step_4+=1
    for i in range(2,len(column)):
        if st.session_state.step_4==i:
            input=datetime.now(ZoneInfo("Asia/Kolkata")).strftime('%Y-%m-%d %H:%M:%S')
            if st.button(f'Add {column[i]}',key=f'TN_oc_{i}'):
                st.session_state.pre_operation_checksheet_df.at[0,column[i]]=input
                st.session_state.step_4+=1
    if st.session_state.step_4>=len(column):
        if st.button('submit',key='submit_poc'):
            try:
                sheet.append_row(st.session_state.pre_operation_checksheet_df.values.tolist()[0])
                time.sleep(2)
                st.success('Data has been submitted!')
            except:
                st.write('Error Observed')

    st.dataframe(st.session_state.pre_operation_checksheet_df)



def sign_in(email,password):
    creds=st.secrets['email_password']
    return creds.get(email)==password

def main_app(email):
    st.write(f"Welcome {email}! This is the main app.")
    tab1,tab2=st.tabs(['Pre Operation Checksheet','In Process and Final Testing Report'])
    with tab1:
        pre_operation_checksheet()
    with tab2:
        in_process_and_final_testing_report()

def login():
    with st.form(key='login_form'):
        email = st.text_input('Email ID', key='email')
        password = st.text_input('Password', type='password', key='password')
        if st.form_submit_button('Submit', key='submit_login'):
            if sign_in(email, password):
                st.session_state.user_email = email
                st.session_state.authenticated = True
                st.success("Logged in successfully!")
                st.rerun() 
            else:
                st.error("Invalid email or password.")

if 'user_email' not in st.session_state:
    st.session_state.user_email = None
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

if st.session_state.authenticated and st.session_state.user_email:
    main_app(st.session_state.user_email)
else:

    login()
