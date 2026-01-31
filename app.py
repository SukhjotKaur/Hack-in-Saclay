# import streamlit as st
# import pandas as pd
# import time
# import plotly.express as px
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Live Viewer", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Initialize twin ------------------
# # Use fixed parameters; these will just be reflected in the data
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # ------------------ Initialize history dataframe ------------------
# columns = ["time", "skin_type", "gene", "compound", "env", "inflammation",
#            "barrier", "hydration", "integrity", "health", "risk"]
# history_df = pd.DataFrame(columns=columns)

# # ------------------ Placeholders ------------------
# plot_area = st.empty()       # single plot placeholder
# progress_area = st.empty()   # risk progress placeholder

# # ------------------ Real-time live viewer ------------------
# t = 0
# while True:  # infinite streaming / can break with Ctrl+C
#     state = twin.step()          # get current twin state
#     risk = assess_risk(state)    # compute risk

#     # Build row dictionary
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Safe concat to avoid FutureWarning
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)

#     # ------------------ Real-time plot ------------------
#     fig = px.line(
#         history_df,
#         x="time",
#         y=["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"],
#         labels={"value": "Level", "variable": "Metric"},
#         title="Skin Metrics Over Time"
#     )
#     fig.update_yaxes(range=[0, 1])
#     fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))

#     # Update the **same plot** each iteration
#     plot_area.plotly_chart(fig, width="stretch")

#     # ------------------ Real-time risk ------------------
#     progress_area.subheader("Current Risk")
#     progress_area.progress(min(max(float(risk), 0.0), 1.0), text=f"Risk: {risk:.2f}")

#     # Increment time
#     t += 1
#     time.sleep(0.5)  # adjust refresh rate as needed

# import streamlit as st
# import pandas as pd
# import numpy as np
# import time
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # Risk threshold and scroll toggle
# risk_threshold = st.sidebar.slider("Risk Threshold", 0.0, 1.0, 0.7)
# scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
# window_size = st.sidebar.number_input("Number of points to show", min_value=10, max_value=100, value=50)

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")

# # Risk description
# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # Actuators container
# actuator_area = st.sidebar.container()

# # KPI container
# kpi_area = st.container()

# # Plot container
# plot_area = st.empty()

# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)

#     # ---------------- KPIs ----------------
#     latest = history_df.iloc[-1]
#     with kpi_area:
#         cols = st.columns(6)
#         for i, var in enumerate(["env", "inflammation", "barrier", "hydration", "integrity", "health"]):
#             cols[i].metric(label=var.capitalize(), value=f"{latest[var]:.2f}")
#         st.metric("Risk", f"{latest['risk']:.2f}")

#     # ---------------- Actuators ----------------
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.5,
#         "Temperature Controller": latest["env"] > 0.8,
#         "pH Solution Pump": latest["integrity"] < 0.6,
#         "Chemical Pump": latest["inflammation"] > 0.7
#     }
#     with actuator_area:
#         st.subheader("Actuators Status")
#         for a, status in actuators.items():
#             st.write(f"{a}: {'ON' if status else 'OFF'}")

#     # ---------------- Graph ----------------
#     if scroll_window:
#         df_plot = history_df.tail(window_size)
#     else:
#         df_plot = history_df

#     fig = go.Figure()

#     # Add lines for metrics
#     for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#         fig.add_trace(go.Scatter(
#             x=df_plot["time"], y=df_plot[var], mode="lines+markers",
#             name=var.capitalize(),
#             hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}<br>Skin: {skin_type}<br>Gene: {gene}<br>Compound: {compound}"
#         ))

#     # Highlight risk > threshold
#     high_risk = df_plot[df_plot["risk"] > risk_threshold]
#     if not high_risk.empty:
#         fig.add_trace(go.Scatter(
#             x=high_risk["time"], y=high_risk["risk"],
#             mode="markers",
#             marker=dict(color="red", size=10, symbol="x"),
#             name="High Risk",
#             hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
#         ))

#     fig.update_layout(
#         yaxis=dict(range=[0, 1]),
#         title="Skin Metrics Over Time",
#         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
#     )

#     plot_area.plotly_chart(fig, width="stretch")

#     t += 1
#     time.sleep(0.5)
# import streamlit as st
# import pandas as pd
# import time
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")

# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # ---------------- Placeholders ----------------
# # KPI placeholders (fixed slots)
# kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
# kpi_colors = {
#     "env": "orange",
#     "inflammation": "red",
#     "barrier": "green",
#     "hydration": "blue",
#     "integrity": "purple",
#     "health": "teal",
#     "risk": "black"
# }
# kpi_cols = st.columns(len(kpi_vars))
# kpi_placeholders = {var: kpi_cols[i].empty() for i, var in enumerate(kpi_vars)}

# # Actuator placeholders (fixed slots)
# actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
# actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# # Graph placeholder
# plot_area = st.empty()

# # ---------------- Simulation Loop ----------------
# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)

#     latest = history_df.iloc[-1]

#     # ---------------- Update KPIs in-place ----------------
#     for var in kpi_vars:
#         kpi_placeholders[var].metric(
#             label=var.capitalize(),
#             value=f"{latest[var]:.2f}",
#             delta="",  # no delta clutter
#         )

#     # ---------------- Update Actuators in-place ----------------
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.5,
#         "Temperature Controller": latest["env"] > 0.8,
#         "pH Solution Pump": latest["integrity"] < 0.6,
#         "Chemical Pump": latest["inflammation"] > 0.7
#     }
#     for name, status in actuators.items():
#         actuator_placeholders[name].markdown(f"**{name}:** {'ON' if status else 'OFF'}")

#     # ---------------- Update Graph ----------------
#     df_plot = history_df.tail(50)  # show last 50 points
#     fig = go.Figure()

#     for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#         fig.add_trace(go.Scatter(
#             x=df_plot["time"], y=df_plot[var],
#             mode="lines+markers",
#             name=var.capitalize(),
#             line=dict(color=kpi_colors[var], width=2),
#             hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}<br>Skin: {skin_type}<br>Gene: {gene}<br>Compound: {compound}"
#         ))

#     # Highlight risk > 0.7 (fixed threshold for visual reference)
#     high_risk = df_plot[df_plot["risk"] > 0.7]
#     if not high_risk.empty:
#         fig.add_trace(go.Scatter(
#             x=high_risk["time"], y=high_risk["risk"],
#             mode="markers",
#             marker=dict(color="red", size=10, symbol="x"),
#             name="High Risk",
#             hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
#         ))

#     fig.update_layout(
#         yaxis=dict(range=[0, 1]),
#         title="Skin Metrics Over Time",
#         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
#     )

#     plot_area.plotly_chart(fig, use_container_width=True)

#     t += 1
#     time.sleep(0.5)




# import streamlit as st
# import pandas as pd
# import time
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # ---------------- Sidebar Config ----------------
# scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
# window_size = st.sidebar.number_input(
#     "Number of points to show", min_value=10, max_value=100, value=50
# )

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")
# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # ---------------- Placeholders ----------------
# # KPI placeholders (fixed slots)
# kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
# kpi_colors = {
#     "env": "#FFA500",          # orange
#     "inflammation": "#FF4136", # red
#     "barrier": "#2ECC40",      # green
#     "hydration": "#0074D9",    # blue
#     "integrity": "#B10DC9",    # purple
#     "health": "#39CCCC",       # teal
#     "risk": "#111111"          # black
# }
# kpi_cols = st.columns(len(kpi_vars))
# kpi_placeholders = {}
# for i, var in enumerate(kpi_vars):
#     # Use a container with background color using st.markdown and HTML
#     kpi_placeholders[var] = kpi_cols[i].empty()

# # Actuator placeholders (fixed slots)
# st.sidebar.subheader("Actuator Status")
# actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
# actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# # Graph placeholder
# plot_area = st.empty()

# # ---------------- Simulation Loop ----------------
# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)

#     latest = history_df.iloc[-1]

#     # ---------------- Update KPIs in-place with colored backgrounds ----------------
#     for var in kpi_vars:
#         color = kpi_colors[var]
#         kpi_html = f"""
#         <div style='
#             background-color:{color};
#             padding:10px;
#             border-radius:5px;
#             text-align:center;
#             color:white;
#             font-weight:bold;
#             '>
#             {var.capitalize()}: {latest[var]:.2f}
#         </div>
#         """
#         kpi_placeholders[var].markdown(kpi_html, unsafe_allow_html=True)

#     # ---------------- Update Actuators in-place ----------------
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.5,
#         "Temperature Controller": latest["env"] > 0.8,
#         "pH Solution Pump": latest["integrity"] < 0.6,
#         "Chemical Pump": latest["inflammation"] > 0.7
#     }
#     for name, status in actuators.items():
#         color = "green" if status else "gray"
#         actuator_placeholders[name].markdown(
#             f"<div style='color:{color}; font-weight:bold'>{name}: {'ON' if status else 'OFF'}</div>",
#             unsafe_allow_html=True
#         )

#     # ---------------- Update Graph ----------------
#     df_plot = history_df.tail(window_size) if scroll_window else history_df
#     fig = go.Figure()

#     for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#         fig.add_trace(go.Scatter(
#             x=df_plot["time"], y=df_plot[var],
#             mode="lines+markers",
#             name=var.capitalize(),
#             line=dict(color=kpi_colors[var], width=2),
#             hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}<br>Skin: {skin_type}<br>Gene: {gene}<br>Compound: {compound}"
#         ))

#     # Highlight risk > 0.7
#     high_risk = df_plot[df_plot["risk"] > 0.7]
#     if not high_risk.empty:
#         fig.add_trace(go.Scatter(
#             x=high_risk["time"], y=high_risk["risk"],
#             mode="markers",
#             marker=dict(color="red", size=10, symbol="x"),
#             name="High Risk",
#             hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
#         ))

#     fig.update_layout(
#         yaxis=dict(range=[0, 1]),
#         title="Skin Metrics Over Time",
#         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
#     )

#     plot_area.plotly_chart(fig, use_container_width=True)

#     t += 1
#     time.sleep(0.5)



# import streamlit as st
# import pandas as pd
# import time
# import numpy as np
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # ---------------- Sidebar Config ----------------
# scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
# window_size = st.sidebar.number_input(
#     "Number of points to show", min_value=10, max_value=100, value=50
# )

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")
# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # ---------------- Placeholders ----------------
# kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
# kpi_colors = {
#     "env": "#FFA500",          # orange
#     "inflammation": "#FF4136", # red
#     "barrier": "#2ECC40",      # green
#     "hydration": "#0074D9",    # blue
#     "integrity": "#B10DC9",    # purple
#     "health": "#39CCCC",       # teal
#     "risk": "#111111"          # black
# }
# kpi_cols = st.columns(len(kpi_vars))
# kpi_placeholders = {}
# for i, var in enumerate(kpi_vars):
#     kpi_placeholders[var] = kpi_cols[i].empty()

# # Actuator placeholders
# st.sidebar.subheader("Actuator Status")
# actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
# actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# # Graph placeholder
# plot_area = st.empty()

# # ---------------- Simulation Loop ----------------
# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)
#     latest = history_df.iloc[-1]

#     # ---------------- Update KPIs in-place (fixed size + colored) ----------------
#     kpi_width = "120px"
#     kpi_height = "80px"
#     for var in kpi_vars:
#         color = kpi_colors[var]
#         kpi_html = f"""
#         <div style='
#             background-color:{color};
#             width:{kpi_width};
#             height:{kpi_height};
#             padding:10px;
#             border-radius:8px;
#             text-align:center;
#             color:white;
#             font-weight:bold;
#             display:flex;
#             flex-direction:column;
#             justify-content:center;
#             align-items:center;
#             '>
#             <div>{var.capitalize()}</div>
#             <div style='font-size:20px'>{latest[var]:.2f}</div>
#         </div>
#         """
#         kpi_placeholders[var].markdown(kpi_html, unsafe_allow_html=True)

#     # ---------------- Update Actuators in-place ----------------
#     # Adding slight randomness to trigger actuators occasionally
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.55 or np.random.rand() < 0.05,
#         "Temperature Controller": latest["env"] > 0.75 or np.random.rand() < 0.05,
#         "pH Solution Pump": latest["integrity"] < 0.65 or np.random.rand() < 0.05,
#         "Chemical Pump": latest["inflammation"] > 0.65 or np.random.rand() < 0.05
#     }
#     for name, status in actuators.items():
#         color = "green" if status else "gray"
#         actuator_placeholders[name].markdown(
#             f"<div style='color:{color}; font-weight:bold'>{name}: {'ON' if status else 'OFF'}</div>",
#             unsafe_allow_html=True
#         )

#     # ---------------- Update Graph ----------------
#     df_plot = history_df.tail(window_size) if scroll_window else history_df
#     fig = go.FigureWidget()

#     for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#         fig.add_scatter(
#             x=df_plot["time"], y=df_plot[var],
#             mode="lines+markers",
#             name=var.capitalize(),
#             line=dict(color=kpi_colors[var], width=2),
#             marker=dict(size=6),
#             hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}"
#         )

#     # Highlight high risk
#     high_risk = df_plot[df_plot["risk"] > 0.7]
#     if not high_risk.empty:
#         fig.add_scatter(
#             x=high_risk["time"], y=high_risk["risk"],
#             mode="markers",
#             marker=dict(color="red", size=10, symbol="x"),
#             name="High Risk",
#             hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
#         )

#     fig.update_layout(
#         yaxis=dict(range=[0, 1]),
#         title="Skin Metrics Over Time",
#         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
#         margin=dict(l=40, r=40, t=40, b=40)
#     )

#     plot_area.plotly_chart(fig, use_container_width=True)

#     t += 1
#     time.sleep(0.5)



# import streamlit as st
# import pandas as pd
# import time
# import numpy as np
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # ---------------- Sidebar Config ----------------
# scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
# window_size = st.sidebar.number_input(
#     "Number of points to show", min_value=10, max_value=100, value=50
# )

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")
# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # ---------------- Placeholders ----------------
# kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
# kpi_colors = {
#     "env": "#FFA500",
#     "inflammation": "#FF4136",
#     "barrier": "#2ECC40",
#     "hydration": "#0074D9",
#     "integrity": "#B10DC9",
#     "health": "#39CCCC",
#     "risk": "#111111"
# }
# kpi_cols = st.columns(len(kpi_vars))
# kpi_placeholders = {}
# for i, var in enumerate(kpi_vars):
#     kpi_placeholders[var] = kpi_cols[i].empty()

# # Actuator placeholders
# st.sidebar.subheader("Actuator Status")
# actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
# actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# # Graph placeholder
# plot_area = st.empty()

# # ---------------- Simulation Loop ----------------
# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)
#     latest = history_df.iloc[-1]

#     # ---------------- Update KPIs ----------------
#     kpi_width = "120px"
#     kpi_height = "80px"
#     for var in kpi_vars:
#         color = kpi_colors[var]
#         kpi_html = f"""
#         <div style='
#             background-color:{color};
#             width:{kpi_width};
#             height:{kpi_height};
#             padding:10px;
#             border-radius:8px;
#             text-align:center;
#             color:white;
#             font-weight:bold;
#             display:flex;
#             flex-direction:column;
#             justify-content:center;
#             align-items:center;
#             '>
#             <div>{var.capitalize()}</div>
#             <div style='font-size:20px'>{latest[var]:.2f}</div>
#         </div>
#         """
#         kpi_placeholders[var].markdown(kpi_html, unsafe_allow_html=True)

#     # ---------------- Update Actuators ----------------
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.55 or np.random.rand() < 0.05,
#         "Temperature Controller": latest["env"] > 0.75 or np.random.rand() < 0.05,
#         "pH Solution Pump": latest["integrity"] < 0.65 or np.random.rand() < 0.05,
#         "Chemical Pump": latest["inflammation"] > 0.65 or np.random.rand() < 0.05
#     }
#     for name, status in actuators.items():
#         color = "green" if status else "gray"
#         actuator_placeholders[name].markdown(
#             f"<div style='color:{color}; font-weight:bold'>{name}: {'ON' if status else 'OFF'}</div>",
#             unsafe_allow_html=True
#         )

#     # ---------------- Update Graph ----------------
#     df_plot = history_df.tail(window_size) if scroll_window else history_df
#     fig = go.Figure()

#     for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#         fig.add_trace(go.Scatter(
#             x=df_plot["time"], y=df_plot[var],
#             mode="lines+markers",
#             name=var.capitalize(),
#             line=dict(color=kpi_colors[var], width=2),
#             marker=dict(size=6),
#             hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}"
#         ))

#     # Highlight high risk
#     high_risk = df_plot[df_plot["risk"] > 0.7]
#     if not high_risk.empty:
#         fig.add_trace(go.Scatter(
#             x=high_risk["time"], y=high_risk["risk"],
#             mode="markers",
#             marker=dict(color="red", size=10, symbol="x"),
#             name="High Risk",
#             hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
#         ))

#     fig.update_layout(
#         yaxis=dict(range=[0, 1]),
#         title="Skin Metrics Over Time",
#         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
#         margin=dict(l=40, r=40, t=40, b=40)
#     )

#     plot_area.plotly_chart(fig, use_container_width=True)

#     t += 1
#     time.sleep(0.5)
# import streamlit as st
# import pandas as pd
# import time
# import numpy as np
# import plotly.graph_objects as go
# from digital_twin.twin import SkinDigitalTwin
# from digital_twin.risk import assess_risk

# # ------------------ Page config ------------------
# st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
# st.title("🧬 Skin Digital Twin Live Viewer")

# # ------------------ Config ------------------
# skin_type = "Normal"
# gene = 0.5
# compound = 0.6
# history_df = pd.DataFrame(columns=[
#     "time", "skin_type", "gene", "compound", "env", "inflammation",
#     "barrier", "hydration", "integrity", "health", "risk"
# ])
# twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# # ---------------- Sidebar Config ----------------
# scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
# window_size = st.sidebar.number_input(
#     "Number of points to show", min_value=10, max_value=100, value=50
# )

# # Skin type display
# st.subheader(f"Skin Type: {skin_type}")
# st.markdown("""
# **Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
# Calculated as a weighted combination of these variables and normalized between 0 and 1.
# """)

# # ---------------- KPI Setup ----------------
# kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
# kpi_colors = {
#     "env": "#FFA500",
#     "inflammation": "#FF4136",
#     "barrier": "#2ECC40",
#     "hydration": "#0074D9",
#     "integrity": "#B10DC9",
#     "health": "#39CCCC",
#     "risk": "#111111"
# }
# kpi_cols = st.columns(len(kpi_vars))
# kpi_placeholders = {}
# for i, var in enumerate(kpi_vars):
#     kpi_placeholders[var] = kpi_cols[i].empty()

# # ---------------- Actuator Setup ----------------
# st.sidebar.subheader("Actuator Status")
# actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
# actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# # ---------------- Graph Setup ----------------
# plot_area = st.empty()

# # Initialize figure once
# fig = go.Figure()
# for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
#     fig.add_trace(go.Scatter(
#         x=[], y=[],
#         mode="lines+markers",
#         name=var.capitalize(),
#         line=dict(color=kpi_colors[var], width=2),
#         marker=dict(size=6),
#         hovertemplate=f"{var}: %{{y:.2f}}<br>Time: %{{x}}"
#     ))

# high_risk_trace = go.Scatter(
#     x=[], y=[],
#     mode="markers",
#     marker=dict(color="red", size=10, symbol="x"),
#     name="High Risk",
#     hovertemplate="Risk: %{y:.2f}<br>Time: %{x}"
# )
# fig.add_trace(high_risk_trace)

# fig.update_layout(
#     title="Skin Metrics Over Time",
#     xaxis_title="Time (hours)",
#     yaxis_title="Metric Value",
#     yaxis=dict(range=[0, 1]),
#     legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
#     margin=dict(l=40, r=40, t=40, b=40)
# )
# plot_chart = plot_area.plotly_chart(fig, use_container_width=True)

# # ---------------- Simulation Loop ----------------
# t = 0
# while True:
#     state = twin.step()
#     risk = assess_risk(state)

#     # Row dict
#     row = {
#         "time": t,
#         "skin_type": skin_type,
#         "gene": gene,
#         "compound": compound,
#         **state,
#         "risk": risk
#     }

#     # Append safely
#     row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
#     history_df = pd.concat([history_df, row_df], ignore_index=True)
#     latest = history_df.iloc[-1]

#     # ---------------- Update KPIs ----------------
#     kpi_width = "120px"
#     kpi_height = "80px"
#     for var in kpi_vars:
#         color = kpi_colors[var]
#         kpi_html = f"""
#         <div style='
#             background-color:{color};
#             width:{kpi_width};
#             height:{kpi_height};
#             padding:10px;
#             border-radius:8px;
#             text-align:center;
#             color:white;
#             font-weight:bold;
#             display:flex;
#             flex-direction:column;
#             justify-content:center;
#             align-items:center;
#             '>
#             <div>{var.capitalize()}</div>
#             <div style='font-size:20px'>{latest[var]:.2f}</div>
#         </div>
#         """
#         kpi_placeholders[var].markdown(kpi_html, unsafe_allow_html=True)

#     # ---------------- Update Actuators ----------------
#     actuators = {
#         "Humidifier": latest["hydration"] < 0.55 or np.random.rand() < 0.05,
#         "Temperature Controller": latest["env"] > 0.75 or np.random.rand() < 0.05,
#         "pH Solution Pump": latest["integrity"] < 0.65 or np.random.rand() < 0.05,
#         "Chemical Pump": latest["inflammation"] > 0.65 or np.random.rand() < 0.05
#     }
#     for name, status in actuators.items():
#         color = "green" if status else "gray"
#         actuator_placeholders[name].markdown(
#             f"<div style='color:{color}; font-weight:bold'>{name}: {'ON' if status else 'OFF'}</div>",
#             unsafe_allow_html=True
#         )

#     # ---------------- Update Graph ----------------
#     df_plot = history_df.tail(window_size) if scroll_window else history_df
#     for i, var in enumerate(["env", "inflammation", "barrier", "hydration", "integrity", "health"]):
#         fig.data[i].x = df_plot["time"]
#         fig.data[i].y = df_plot[var]

#     # Update high risk markers
#     high_risk = df_plot[df_plot["risk"] > 0.7]
#     fig.data[-1].x = high_risk["time"]
#     fig.data[-1].y = high_risk["risk"]

#     # Update chart in-place
#     plot_chart.plotly_chart(fig, use_container_width=True)

#     t += 1
#     time.sleep(0.5)


import streamlit as st
import pandas as pd
import numpy as np
import time
import plotly.graph_objects as go
from digital_twin.twin import SkinDigitalTwin
from digital_twin.risk import assess_risk

# ------------------ Page config ------------------
st.set_page_config(page_title="Skin Digital Twin Dashboard", layout="wide")
st.title("🧬 Skin Digital Twin Live Viewer")

# ------------------ Config ------------------
skin_type = "Normal"
gene = 0.5
compound = 0.6

history_df = pd.DataFrame(columns=[
    "time", "skin_type", "gene", "compound", "env", "inflammation",
    "barrier", "hydration", "integrity", "health", "risk"
])

twin = SkinDigitalTwin(skin_type=skin_type, gene=gene)

# ---------------- Sidebar Config ----------------
scroll_window = st.sidebar.checkbox("Scroll last N points", value=True)
window_size = st.sidebar.number_input(
    "Number of points to show", min_value=10, max_value=200, value=50
)

# ---------------- Skin info ----------------
st.subheader(f"Skin Type: {skin_type}")
st.markdown("""
**Risk** indicates potential skin reaction based on inflammation, barrier, hydration, and integrity.
Calculated as a weighted combination of these variables and normalized between 0 and 1.
""")

# ---------------- KPI placeholders ----------------
kpi_vars = ["env", "inflammation", "barrier", "hydration", "integrity", "health", "risk"]
kpi_colors = {
    "env": "#FFA500",
    "inflammation": "#FF4136",
    "barrier": "#2ECC40",
    "hydration": "#0074D9",
    "integrity": "#B10DC9",
    "health": "#39CCCC",
    "risk": "#111111"
}

kpi_cols = st.columns(len(kpi_vars))
kpi_placeholders = {}
for i, var in enumerate(kpi_vars):
    kpi_placeholders[var] = kpi_cols[i].empty()

# ---------------- Actuator placeholders ----------------
st.sidebar.subheader("Actuator Status")
actuator_names = ["Humidifier", "Temperature Controller", "pH Solution Pump", "Chemical Pump"]
actuator_placeholders = {name: st.sidebar.empty() for name in actuator_names}

# ---------------- Graph placeholder ----------------
plot_area = st.empty()

# ---------------- Initialize FigureWidget for smooth updates ----------------
fig = go.FigureWidget()
for var in ["env", "inflammation", "barrier", "hydration", "integrity", "health"]:
    fig.add_scatter(
        name=var.capitalize(),
        line=dict(color=kpi_colors[var], width=2),
        mode="lines+markers"
    )

fig.update_layout(
    yaxis=dict(range=[0, 1], title="Value"),
    xaxis=dict(title="Time"),
    title="Skin Metrics Over Time",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=40, r=40, t=40, b=40)
)

plot_area.plotly_chart(fig, use_container_width=True)

# ---------------- Simulation Loop ----------------
t = 0
while True:
    state = twin.step()
    risk = assess_risk(state)

    # Append new row to history
    row = {
        "time": t,
        "skin_type": skin_type,
        "gene": gene,
        "compound": compound,
        **state,
        "risk": risk
    }
    row_df = pd.DataFrame([{col: row.get(col, None) for col in history_df.columns}])
    history_df = pd.concat([history_df, row_df], ignore_index=True)
    latest = history_df.iloc[-1]

    # ---------------- Update KPIs ----------------
    kpi_width = "120px"
    kpi_height = "80px"
    for var in kpi_vars:
        color = kpi_colors[var]
        kpi_html = f"""
        <div style='
            background-color:{color};
            width:{kpi_width};
            height:{kpi_height};
            padding:10px;
            border-radius:8px;
            text-align:center;
            color:white;
            font-weight:bold;
            display:flex;
            flex-direction:column;
            justify-content:center;
            align-items:center;
            '>
            <div>{var.capitalize()}</div>
            <div style='font-size:20px'>{latest[var]:.2f}</div>
        </div>
        """
        kpi_placeholders[var].markdown(kpi_html, unsafe_allow_html=True)

    # ---------------- Update Actuators ----------------
    actuators = {
        "Humidifier": latest["hydration"] < 0.55 or np.random.rand() < 0.05,
        "Temperature Controller": latest["env"] > 0.75 or np.random.rand() < 0.05,
        "pH Solution Pump": latest["integrity"] < 0.65 or np.random.rand() < 0.05,
        "Chemical Pump": latest["inflammation"] > 0.65 or np.random.rand() < 0.05
    }
    for name, status in actuators.items():
        color = "green" if status else "gray"
        actuator_placeholders[name].markdown(
            f"<div style='color:{color}; font-weight:bold'>{name}: {'ON' if status else 'OFF'}</div>",
            unsafe_allow_html=True
        )

    # ---------------- Update Graph ----------------
    df_plot = history_df.tail(window_size) if scroll_window else history_df

    for i, var in enumerate(["env", "inflammation", "barrier", "hydration", "integrity", "health"]):
        fig.data[i].x = df_plot["time"]
        fig.data[i].y = df_plot[var]

    plot_area.plotly_chart(fig, use_container_width=True)

    t += 1
    time.sleep(0.5)

