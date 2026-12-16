"""Exploration train uniquement, filtres et export CSV sans écriture sur disque."""
import math
import pandas as pd
import streamlit as st

from application.components.layout import guarded_page, page_header
from application.services.cache import get_reports, get_training
from application.services.data import filter_training

DEFAULT_COLUMNS = ['dteday','hr','season','workingday','weathersit','temp','hum','windspeed','cnt']


def reset_filters():
    """Restaurer les filtres et la pagination sans modifier les données."""
    frame = get_training()
    defaults = {'e_start':frame.dteday.min().date(), 'e_end':frame.dteday.max().date(),
                'e_hours':(0,23), 'e_seasons':[1,2,3,4], 'e_working':[0,1],
                'e_weather':[1,2,3,4], 'e_columns':DEFAULT_COLUMNS.copy(), 'e_page':1,
                'e_size':25, 'e_dictionary_search':''}
    st.session_state.update(defaults)


@guarded_page
def render():
    frame, reports = get_training(), get_reports()
    page_header('TRAINING DATA / EXPLORER','Explore the observations behind the model.',
        'Filter the training partition, inspect original variables and export only the rows you need.')
    st.info(f'Train only · {len(frame):,} observations · {frame.dteday.min():%d %b %Y}–{frame.dteday.max():%d %b %Y}. Validation and test are excluded from exploration.')
    st.button('Reset all filters', key='e_reset', on_click=reset_filters, icon=':material/restart_alt:')
    with st.expander('Filter observations',expanded=True):
        first,second,third = st.columns(3)
        start = first.date_input('Start date',frame.dteday.min().date(),min_value=frame.dteday.min().date(),max_value=frame.dteday.max().date(),key='e_start')
        end = second.date_input('End date',frame.dteday.max().date(),min_value=frame.dteday.min().date(),max_value=frame.dteday.max().date(),key='e_end')
        hours = third.slider('Hour range',0,23,(0,23),key='e_hours')
        seasons = first.multiselect('Season code',[1,2,3,4],default=[1,2,3,4],format_func=lambda value:f'Season {value}',key='e_seasons')
        working = second.multiselect('Day type',[0,1],default=[0,1],format_func=lambda value:'Working day' if value else 'Non-working day',key='e_working')
        weather = third.multiselect('Weather code',[1,2,3,4],default=[1,2,3,4],key='e_weather')
        st.caption('Original season codes are retained; seasonal labels have empirical support and conflicting source documentation. Weather 4 has very limited training support.')
    try:
        filtered = filter_training(frame,start,end,seasons,hours,working,weather)
    except ValueError as error:
        st.error(str(error))
        return
    st.subheader(f'{len(filtered):,} matching observations')
    columns = st.multiselect('Columns to display and export',list(frame.columns),
        default=DEFAULT_COLUMNS,key='e_columns')
    st.caption('casual and registered are descriptive counts only. Their sum is cnt; neither is a prediction input. temp, atemp and windspeed retain their normalized scales.')
    if not columns:
        st.info('Select at least one column to display or export.')
    elif filtered.empty:
        st.info('No training observations match these filters. Try a wider date range or more categories.')
    else:
        controls = st.columns([1,1,2])
        size = controls[0].selectbox('Rows per page',[25,50,100],key='e_size')
        signature = (start,end,tuple(seasons),tuple(hours),tuple(working),tuple(weather),tuple(columns),size)
        if st.session_state.get('e_filter_signature') != signature:
            st.session_state['e_page'] = 1
            st.session_state['e_filter_signature'] = signature
        pages = max(1,math.ceil(len(filtered)/size))
        if st.session_state.get('e_page',1) > pages:
            st.session_state['e_page'] = 1
        page = controls[1].number_input('Page',min_value=1,max_value=pages,value=1,step=1,key='e_page')
        controls[2].caption(f'Page {page} of {pages} · export includes every filtered row in the selected columns.')
        st.dataframe(filtered.loc[:,columns].iloc[(page-1)*size:page*size],hide_index=True,width='stretch')
        st.download_button('Download filtered CSV',filtered.loc[:,columns].to_csv(index=False,date_format='%Y-%m-%d').encode('utf-8'),
            file_name='bikeshare_train_filtered.csv',mime='text/csv',key='e_download')
    with st.expander('Data dictionary · verified source descriptions'):
        search = st.text_input('Find a variable', key='e_dictionary_search', placeholder='For example: hum or humidity')
        variables = reports['dictionary']['variables']
        dictionary = pd.DataFrame([{'Variable':v['name'],'Label':v['label_en'],'Description':v['description_en'],
            'Stored type':v['storage_type'],'Documentation status':v['documentation_status']} for v in variables])
        if search.strip():
            dictionary = dictionary[dictionary[['Variable','Label','Description']].apply(
                lambda column:column.str.contains(search.strip(), case=False, regex=False)).any(axis=1)]
        if dictionary.empty:
            st.info('No dictionary entries match your search. Try an original variable name.')
        else:
            st.dataframe(dictionary,hide_index=True,width='stretch')
        st.caption('Source: docs/data_dictionary.json. Unknown physical units remain unknown; no Celsius or physical wind conversion is applied.')


render()
