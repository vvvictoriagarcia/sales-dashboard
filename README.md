<h2>About this project</h2>

<p>This interactive dashboard was built to simulate a real-world business intelligence tool for an e-commerce company. The goal was to go beyond static charts and create a fully filterable, dynamic experience where a business user can explore sales performance without writing a single line of code.</p>

<p>The dataset covers 5,000 orders across 3 years (2022–2024), 5 product categories, 5 regions, and 3 customer segments (B2C, B2B, Enterprise), generated with realistic seasonality patterns — including a Q4 holiday spike and a summer uplift.</p>

<h2>What I built</h2>

<p>The dashboard answers the key questions a sales or ops team would ask on a weekly basis:</p>

<ul>
  <li>How is revenue trending month over month?</li>
  <li>Which categories and products drive the most revenue?</li>
  <li>Which region is underperforming and by how much?</li>
  <li>Is the Enterprise segment actually more valuable per customer than B2C?</li>
  <li>Who are the top-performing salespeople by margin, not just volume?</li>
</ul>

<p>Every chart updates in real time based on the sidebar filters (year, region, category, segment), making it easy to slice the data and find answers fast.</p>

<h2>Technical decisions</h2>

<ul>
  <li><strong>Streamlit</strong> for the app framework — fast to build, easy to deploy, and the resulting app is shareable via a public URL with zero setup for the end user</li>
  <li><strong>Plotly</strong> for all charts — interactive tooltips, zoom, and hover details out of the box</li>
  <li><strong>@st.cache_data</strong> on the data loading function so filters don't re-read the CSV on every interaction</li>
  <li><strong>Path-relative file loading</strong> so the app works both locally and on Streamlit Cloud without config changes</li>
</ul>

<h2>Live demo</h2>

<p><a href="https://mjem99cyidscau9vulmgqm.streamlit.app/">View the live dashboard →</a></p>
<img width="1919" height="918" alt="image" src="https://github.com/user-attachments/assets/808c7163-74c0-4781-b98e-fb812caa9c1d" />
<img width="1919" height="923" alt="image" src="https://github.com/user-attachments/assets/889d2ef7-7254-4346-9ceb-e76d71f17195" />
<img width="1919" height="924" alt="image" src="https://github.com/user-attachments/assets/93d971dc-0224-4a6c-b642-927881d1c38c" />

