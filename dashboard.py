import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

df = pd.read_csv('day.csv')

df['dteday'] = pd.to_datetime(df['dteday'])
season_map   = {1: 'Spring', 2: 'Summer', 3: 'Fall', 4: 'Winter'}
weather_map  = {
    1: 'Clear',
    2: 'Mist/Cloudy',
    3: 'Light Rain/Snow',
    4: 'Heavy Rain/Snow'
}
weekday_map  = {0: 'Sun', 1: 'Mon', 2: 'Tue', 3: 'Wed', 4: 'Thu', 5: 'Fri', 6: 'Sat'}
yr_map       = {0: '2011', 1: '2012'}
df['season_label'] = df['season'].map(season_map)
df['weather_label'] = df['weathersit'].map(weather_map)
df['weekday_label'] = df['weekday'].map(weekday_map)
df['year_label'] = df['yr'].map(yr_map)

df_filtered = df.copy()

st.set_page_config(layout='wide')
st.title('Analisis Penyewaan Sepeda')

col1, col2 = st.columns(2)

selected_season = col1.multiselect(
    'Pilih Musim',
    df['season_label'].unique(),
    default=df['season_label'].unique()
)
df_filtered = df_filtered[df_filtered['season_label'].isin(selected_season)]

selected_weather = col2.multiselect(
    'Pilih Kondisi Cuaca',
    df['weather_label'].unique(),
    default=df['weather_label'].unique()
)
df_filtered = df_filtered[df_filtered['weather_label'].isin(selected_weather)]

st.subheader('Eksploratori')
col1, col2 = st.columns(2)

fig = px.histogram(
    df_filtered,
    x='cnt',
    nbins=30,
    title='Distribusi Jumlah Total Penyewaan Sepeda (cnt)',
    labels={'cnt': 'Jumlah Penyewaan'},
)
fig.update_layout(yaxis_title='Frekuensi')
col1.plotly_chart(fig, use_container_width=True)

season_avg = df_filtered.groupby('season_label')['cnt'].mean().reindex(['Spring','Summer','Fall','Winter']).reset_index()
season_avg.columns = ['season_label', 'avg_cnt']
fig = px.bar(
    season_avg,
    x='season_label',
    y='avg_cnt',
    title='Rata-rata Penyewaan per Musim',
    labels={
        'season_label': 'Musim',
        'avg_cnt': 'Rata-rata Penyewaan'
    }
)
col2.plotly_chart(fig, use_container_width=True)

num_cols = ['temp','atemp','hum','windspeed','casual','registered','cnt']
corr = df_filtered[num_cols].corr()
fig = px.imshow(
    corr,
    text_auto=".2f",
    color_continuous_scale='RdBu_r',
    title='Heatmap Korelasi Antar Variabel Numerik'
)
col1.plotly_chart(fig, use_container_width=True)

monthly = df_filtered.groupby(['year_label', 'mnth'])['cnt'].mean().reset_index()
month_map = {
    1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
    7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'
}
monthly['month_name'] = monthly['mnth'].map(month_map)
fig = px.line(
    monthly,
    x='month_name',
    y='cnt',
    color='year_label',
    title='Tren Rata-rata Penyewaan Sepeda Bulanan (2011 vs 2012)',
    labels={
        'month_name': 'Bulan',
        'cnt': 'Rata-rata Penyewaan',
        'year_label': 'Tahun'
    }
)
col2.plotly_chart(fig, use_container_width=True)

st.markdown('''
**Insight:**
- Distribusi cnt cenderung normal dengan sedikit skewed ke kanan, dengan puncak sekitar 4000-5000 penyewaan per hari.
- Korelasi tertinggi dengan jumlah penyewaan (cnt) adalah suhu (temp/atemp) dengan nilai 0.63, menunjukkan bahwa hari yang lebih hangat mendorong lebih banyak penyewaan.
- Kelembaban berkorelasi negatif (-0.10) dan kecepatan angin juga negatif (-0.23).
- Tren bulanan menunjukkan pola musiman, penyewaan meningkat dari awal tahun, paling tinggi di musim panas/gugur, lalu turun di akhir tahun.
- Tahun 2012 lebih tinggi dari 2011, menunjukkan pertumbuhan bisnis.
''')

season_order = ['Spring', 'Summer', 'Fall', 'Winter']
weather_order = ['Clear', 'Mist/Cloudy', 'Light Rain/Snow']

st.subheader('Eksplanatori')
st.markdown('#### Pertanyaan 1: Bagaimana pengaruh musim dan kondisi cuaca terhadap jumlah total penyewaan sepeda harian?')
col1, col2, col3 = st.columns(3)

fig = px.box(
    df_filtered,
    x='season_label',
    y='cnt',
    category_orders={'season_label': season_order},
    title='Distribusi Penyewaan per Musim',
    labels={
        'season_label': 'Musim',
        'cnt': 'Jumlah Penyewaan (cnt)'
    }
)
col1.plotly_chart(fig, use_container_width=True)

fig = px.box(
    df_filtered,
    x='weather_label',
    y='cnt',
    category_orders={'weather_label': weather_order},
    title='Distribusi Penyewaan per Kondisi Cuaca',
    labels={
        'weather_label': 'Kondisi Cuaca',
        'cnt': 'Jumlah Penyewaan (cnt)'
    }
)
col2.plotly_chart(fig, use_container_width=True)

fig = px.scatter(
    df_filtered,
    x='temp',
    y='cnt',
    trendline='ols',
    title='Korelasi Antara Suhu dan Jumlah Penyewaan',
    labels={
        'temp': 'Suhu',
        'cnt': 'Jumlah Penyewaan (cnt)'
    }
)
col3.plotly_chart(fig, use_container_width=True)

st.markdown('#### Pertanyaan 2: Bagaimana pola penyewaan sepeda berdasarkan hari kerja vs hari libur, dan apakah ada perbedaan signifikan antara pengguna kasual dan terdaftar?')

weekday_order = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
weekday_avg = df_filtered.groupby('weekday_label')[['casual','registered']].mean().reindex(weekday_order)
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=weekday_order,
    y=weekday_avg['casual'],
    mode='lines+markers',
    name='Casual'
))
fig.add_trace(go.Scatter(
    x=weekday_order,
    y=weekday_avg['registered'],
    mode='lines+markers',
    name='Registered'
))
fig.update_layout(
    title='Rata-rata Penyewaan per Hari dalam Seminggu',
    xaxis_title='Hari',
    yaxis_title='Rata-rata Penyewaan',
    legend_title='Tipe Pengguna'
)
st.plotly_chart(fig, use_container_width=True)

st.markdown('**Insight:**')

col1, col2 = st.columns(2)

col1.markdown('''
- Musim Gugur (Fall) memiliki rata-rata penyewaan tertinggi, diikuti Summer dan Winter, sedangkan Spring terendah. Hal ini menunjukkan bahwa cuaca yang tidak terlalu panas maupun dingin paling ideal untuk bersepeda.
- Kondisi cuaca jelas berpengaruh, hari cerah (Clear) menghasilkan rata-rata penyewaan jauh lebih tinggi dibanding hari berkabut, dan hari hujan/bersalju ringan menghasilkan penyewaan paling sedikit.
- Scatter plot suhu vs penyewaan memperlihatkan tren positif yang jelas, semakin hangat suhu, semakin banyak penyewaan.
''')

col2.markdown('''
- Pengguna kasual jauh lebih aktif di akhir pekan dan hari libur dibanding hari kerja, menandakan mereka bersepeda untuk rekreasi.
- Pengguna terdaftar menunjukkan pola berlawanan, lebih tinggi di hari kerja dibanding akhir pekan, mengindikasikan mereka menggunakan sepeda sebagai transportasi harian.
''')

st.subheader('Conclusion')
col1, col2 = st.columns(2)

col1.text('Musim dan kondisi cuaca memiliki pengaruh signifikan terhadap jumlah penyewaan sepeda harian. Musim Gugur (Fall) mencatat rata-rata penyewaan tertinggi, sementara Spring paling rendah. Cuaca cerah (Clear) memiliki tingkat penyewaan tertinggi, sedangkan hujan/salju ringan menurunkan tingkat penyewaan. Suhu berkorelasi positif kuat dengan penyewaan. Rekomendasi: strategi promosi sebaiknya difokuskan di musim gugur dan musim panas, serta menyiapkan antisipasi penurunan di musim dingin dan hari hujan.')
col2.text('Terdapat perbedaan yang jelas antara pengguna kasual dan terdaftar. Pengguna kasual dominan di akhir pekan dan hari libur, sedangkan pengguna terdaftar aktif di hari kerja. Pengguna terdaftar berkontribusi tinggi dari total penyewaan harian. Rekomendasi: program loyalitas dan insentif berlangganan untuk mempertahankan pengguna terdaftar akan memberikan dampak yang bagus untuk bisnis, sementara promosi akhir pekan dapat menarik lebih banyak pengguna kasual baru.')
