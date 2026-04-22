import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import database as db
import auth
import ai_chat
import goals as gls

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VitalTrack · IMC & Peso",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }

.main-header {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    padding: 1.5rem 2rem; border-radius: 16px; margin-bottom: 1.5rem;
    text-align: center; color: white;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
}
.goal-card {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 1px solid #667eea44; border-radius: 14px;
    padding: 1.5rem; color: white; margin-bottom: 1rem;
}
.plan-card {
    background: linear-gradient(135deg, #0d1b2a, #1b2838);
    border: 1px solid #38ef7d33; border-radius: 12px;
    padding: 1.2rem; color: #e0e0e0; margin-bottom: 0.8rem;
}
.day-pill {
    display: inline-block; background: #667eea22;
    border: 1px solid #667eea66; border-radius: 20px;
    padding: 0.2rem 0.8rem; font-size: 0.8rem;
    color: #a5b4fc; font-weight: 600; margin-bottom: 0.4rem;
}
.tip-box {
    background: #38ef7d11; border-left: 3px solid #38ef7d;
    border-radius: 0 8px 8px 0; padding: 0.6rem 1rem;
    margin: 0.3rem 0; font-size: 0.88rem; color: #d1fae5;
}
.warning-box {
    background: #ffa72611; border-left: 3px solid #ffa726;
    border-radius: 0 8px 8px 0; padding: 0.7rem 1rem;
    margin: 0.5rem 0; color: #ffd580;
}
.stButton > button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white; border: none; border-radius: 8px;
    padding: 0.5rem 2rem; font-family: 'Space Grotesk', sans-serif;
    font-weight: 600; transition: all 0.3s;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(102,126,234,0.4);
}
div[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f2027 0%, #203a43 100%);
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def get_bmi_category(bmi):
    if bmi < 18.5:   return "Bajo peso",  "#4fc3f7", "🔵"
    elif bmi < 25:   return "Normal",     "#66bb6a", "🟢"
    elif bmi < 30:   return "Sobrepeso",  "#ffa726", "🟡"
    else:            return "Obesidad",   "#ef5350", "🔴"

def calculate_bmi(weight_kg, height_cm):
    return round(weight_kg / (height_cm / 100) ** 2, 2)


# ── Login / Register ──────────────────────────────────────────────────────────
def show_login_page():
    st.markdown("""
    <div class="main-header">
        <h1 style="margin:0">⚖️ VitalTrack</h1>
        <p style="opacity:0.75; margin:0.3rem 0 0">Monitoreo de Peso · IMC · Metas · IA</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔑 Iniciar Sesión", "📝 Registrarse"])

        with tab1:
            with st.form("login_form"):
                username = st.text_input("Usuario")
                password = st.text_input("Contraseña", type="password")
                if st.form_submit_button("Entrar", use_container_width=True):
                    user = auth.login(username, password)
                    if user:
                        st.session_state.user = user
                        st.session_state.logged_in = True
                        st.rerun()
                    else:
                        st.error("❌ Usuario o contraseña incorrectos")

        with tab2:
            with st.form("register_form"):
                st.markdown("#### Datos básicos")
                c1, c2 = st.columns(2)
                with c1:
                    new_user  = st.text_input("Usuario")
                    new_pass  = st.text_input("Contraseña", type="password")
                    altura    = st.number_input("Altura (cm)", 100, 250, 170)
                    age       = st.number_input("Edad", 10, 100, 25)
                with c2:
                    new_email = st.text_input("Email")
                    new_pass2 = st.text_input("Confirmar contraseña", type="password")
                    sex       = st.selectbox("Sexo", ["Masculino", "Femenino", "No especificado"])
                    activity  = st.selectbox("Nivel de actividad", list(gls.ACTIVITY_MULTIPLIERS.keys()))

                st.markdown("#### Preferencias y Meta")
                c3, c4 = st.columns(2)
                with c3:
                    diet_pref = st.selectbox("Preferencia alimenticia",
                        ["Sin preferencia", "Vegetariano", "Vegano", "Sin gluten", "Sin lactosa"])
                    target_w  = st.number_input("Peso objetivo (kg) — opcional", 0.0, 300.0, 0.0, 0.5)
                with c4:
                    target_weeks = st.number_input("Plazo para lograrlo (semanas)", 1, 104, 12)

                if st.form_submit_button("Crear cuenta", use_container_width=True):
                    if new_pass != new_pass2:
                        st.error("❌ Las contraseñas no coinciden")
                    elif len(new_pass) < 6:
                        st.error("❌ Mínimo 6 caracteres en la contraseña")
                    elif not new_user or not new_email:
                        st.error("❌ Completa todos los campos obligatorios")
                    else:
                        tw = target_w if target_w > 0 else None
                        ok, msg = auth.register(new_user, new_email, new_pass, altura,
                                                age, sex, activity, diet_pref, tw, target_weeks)
                        if ok:
                            st.success(f"✅ {msg} ¡Inicia sesión!")
                        else:
                            st.error(f"❌ {msg}")


# ── Dashboard shell ───────────────────────────────────────────────────────────
def show_dashboard():
    user    = st.session_state.user
    records = db.get_user_records(user["id"])

    with st.sidebar:
        st.markdown(f"### 👤 {user['username']}")
        st.markdown(f"📏 {user['height_cm']} cm · 🎂 {user.get('age','?')} años")
        st.markdown(f"🏃 {user.get('activity_level','—')}")
        st.markdown(f"🥗 {user.get('diet_pref','—')}")
        st.divider()
        page = st.radio("Navegación", [
            "📊 Dashboard", "➕ Registrar", "📈 Historial",
            "🎯 Mi Meta", "🍽️ Plan Alimenticio", "🏋️ Plan de Ejercicio",
            "⚙️ Mi Perfil", "🤖 Chat IA"
        ], label_visibility="collapsed")
        st.divider()
        if st.button("🚪 Cerrar sesión", use_container_width=True):
            st.session_state.clear(); st.rerun()

    st.markdown(f"""
    <div class="main-header">
        <h2 style="margin:0">⚖️ VitalTrack</h2>
        <p style="opacity:0.7; margin:0.2rem 0 0">
            Hola, <strong>{user['username']}</strong> · {datetime.now().strftime("%d %b %Y")}
        </p>
    </div>
    """, unsafe_allow_html=True)

    pages = {
        "📊 Dashboard":        lambda: show_dashboard_page(user, records),
        "➕ Registrar":        lambda: show_register_weight_page(user),
        "📈 Historial":        lambda: show_history_page(records),
        "🎯 Mi Meta":          lambda: show_goal_page(user, records),
        "🍽️ Plan Alimenticio": lambda: show_meal_plan_page(user, records),
        "🏋️ Plan de Ejercicio":lambda: show_exercise_plan_page(user, records),
        "⚙️ Mi Perfil":        lambda: show_profile_page(user),
        "🤖 Chat IA":          lambda: show_ai_chat_page(user, records),
    }
    pages[page]()


# ── Pages ─────────────────────────────────────────────────────────────────────
def show_dashboard_page(user, records):
    if not records:
        st.info("📋 Aún no tienes registros. Ve a **➕ Registrar** para comenzar.")
        return

    df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    latest = df.iloc[-1]
    bmi_val = latest["bmi"]
    category, color, emoji = get_bmi_category(bmi_val)

    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    prev_w = df.iloc[-2]["weight"] if len(df) > 1 else None
    prev_b = df.iloc[-2]["bmi"]   if len(df) > 1 else None
    col1.metric("⚖️ Peso actual",   f"{latest['weight']} kg",
                f"{latest['weight']-prev_w:.1f} kg" if prev_w else None)
    col2.metric("📊 IMC actual",    f"{bmi_val}",
                f"{bmi_val-prev_b:.2f}" if prev_b else None)
    col3.metric("🏷️ Categoría",     f"{emoji} {category}")
    col4.metric("📅 Registros",     len(df))

    # Meta progress
    target = user.get("target_weight")
    if target:
        st.divider()
        diff = round(latest["weight"] - target, 2)
        progress = max(0, min(1, 1 - abs(diff) / abs(df.iloc[0]["weight"] - target + 0.001)))
        col_a, col_b = st.columns([2, 1])
        with col_a:
            st.markdown(f"**🎯 Meta: {target} kg** — te faltan **{abs(diff):.1f} kg** por {'perder' if diff>0 else 'ganar'}")
            st.progress(progress)
        with col_b:
            weeks = user.get("target_weeks", 12) or 12
            weekly = gls.calc_weekly_loss_needed(latest["weight"], target, weeks)
            st.metric("kg/semana necesarios", f"{abs(weekly):.2f}")

    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        fig = px.line(df, x="date", y="weight", title="📈 Evolución del Peso",
                      markers=True, color_discrete_sequence=["#667eea"])
        if target:
            fig.add_hline(y=target, line_dash="dash", line_color="#38ef7d",
                          annotation_text=f"Meta: {target} kg")
        fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Space Grotesk"),
                          xaxis_title="Fecha", yaxis_title="Peso (kg)")
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        fig2 = px.area(df, x="date", y="bmi", title="📊 Evolución del IMC",
                       color_discrete_sequence=["#38ef7d"])
        for val, label in [(18.5,"Bajo peso"),(25,"Sobrepeso"),(30,"Obesidad")]:
            fig2.add_hline(y=val, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text=label)
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font=dict(family="Space Grotesk"),
                           xaxis_title="Fecha", yaxis_title="IMC")
        st.plotly_chart(fig2, use_container_width=True)

    # Gauge IMC
    fig_g = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=bmi_val,
        title={"text": f"IMC — {category} {emoji}", "font": {"size":18}},
        delta={"reference": 22},
        gauge={
            "axis": {"range": [10, 45]},
            "bar":  {"color": color},
            "steps": [
                {"range":[10,18.5],"color":"rgba(79,195,247,0.15)"},
                {"range":[18.5,25],"color":"rgba(102,187,106,0.15)"},
                {"range":[25,30], "color":"rgba(255,167,38,0.15)"},
                {"range":[30,45], "color":"rgba(239,83,80,0.15)"},
            ]
        }
    ))
    fig_g.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(family="Space Grotesk", color="white"), height=280)
    st.plotly_chart(fig_g, use_container_width=True)


def show_register_weight_page(user):
    st.subheader("➕ Registrar Peso")
    col1, col2 = st.columns([1,1])
    with col1:
        with st.form("weight_form"):
            weight = st.number_input("⚖️ Peso (kg)", 20.0, 300.0, 70.0, 0.1, format="%.1f")
            notes  = st.text_area("📝 Notas (opcional)")
            if st.form_submit_button("💾 Guardar", use_container_width=True):
                bmi = calculate_bmi(weight, user["height_cm"])
                db.add_record(user["id"], weight, bmi, notes)
                category, _, emj = get_bmi_category(bmi)
                st.success(f"✅ Guardado — IMC: **{bmi}** ({emj} {category})")
                st.balloons()
    with col2:
        st.markdown("### 📏 Referencia IMC")
        st.table(pd.DataFrame({
            "Categoría": ["🔵 Bajo peso","🟢 Normal","🟡 Sobrepeso","🔴 Obesidad"],
            "IMC":       ["< 18.5","18.5–24.9","25–29.9","≥ 30"]
        }))
        peso_calc = st.number_input("Calcula tu IMC", 20.0, 300.0, 70.0, 0.1)
        bmi_c = calculate_bmi(peso_calc, user["height_cm"])
        cat_c, _, emj_c = get_bmi_category(bmi_c)
        st.info(f"IMC: **{bmi_c}** → {emj_c} {cat_c}")


def show_history_page(records):
    st.subheader("📈 Historial de Registros")
    if not records:
        st.info("Sin registros aún."); return
    df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
    df["date"] = pd.to_datetime(df["date"])
    df["Categoría"] = df["bmi"].apply(lambda x: get_bmi_category(x)[0])
    df = df.sort_values("date", ascending=False)

    c1, c2 = st.columns(2)
    with c1: d_from = st.date_input("Desde", df["date"].min().date())
    with c2: d_to   = st.date_input("Hasta", df["date"].max().date())
    mask = (df["date"].dt.date >= d_from) & (df["date"].dt.date <= d_to)
    filtered = df[mask]

    st.dataframe(filtered[["date","weight","bmi","Categoría","notes"]].rename(columns={
        "date":"Fecha","weight":"Peso (kg)","bmi":"IMC","notes":"Notas"
    }), use_container_width=True, hide_index=True)

    fig = px.scatter(filtered, x="date", y="weight", size="bmi", color="Categoría",
                     title="🔍 Distribución de registros",
                     color_discrete_map={"Bajo peso":"#4fc3f7","Normal":"#66bb6a",
                                         "Sobrepeso":"#ffa726","Obesidad":"#ef5350"})
    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Space Grotesk"))
    st.plotly_chart(fig, use_container_width=True)


def show_goal_page(user, records):
    st.subheader("🎯 Mi Meta de Peso")

    # Recargar usuario fresco
    user = db.get_user_by_username(user["username"])
    st.session_state.user = user

    current_w = None
    if records:
        df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
        current_w = df.sort_values("date").iloc[-1]["weight"]

    col1, col2 = st.columns([1,1])
    with col1:
        st.markdown("### ✏️ Configurar meta")
        with st.form("goal_form"):
            target_w = st.number_input("🎯 Peso objetivo (kg)",
                                       min_value=30.0, max_value=300.0,
                                       value=float(user.get("target_weight") or (current_w or 70)),
                                       step=0.5, format="%.1f")
            target_wk = st.number_input("📅 Plazo (semanas)", 1, 104,
                                        int(user.get("target_weeks") or 12))
            if st.form_submit_button("💾 Guardar meta", use_container_width=True):
                db.update_user_goal(user["id"], target_w, target_wk)
                st.session_state.user = db.get_user_by_username(user["username"])
                user = st.session_state.user
                st.success("✅ ¡Meta guardada!")
                st.rerun()

    with col2:
        if current_w and user.get("target_weight"):
            goal = gls.get_goal_summary(user, current_w)
            if goal["has_goal"]:
                st.markdown("### 📊 Resumen de tu meta")

                # Fecha estimada
                eta = datetime.now() + timedelta(weeks=goal["weeks"])

                st.markdown(f"""
                <div class="goal-card">
                    <h4 style="color:#a5b4fc; margin:0 0 1rem">📋 Detalles</h4>
                    <p>⚖️ Peso actual: <strong>{goal['current_weight']} kg</strong></p>
                    <p>🎯 Peso objetivo: <strong>{goal['target_weight']} kg</strong></p>
                    <p>📉 Total a {goal['direction']}: <strong>{goal['diff_kg']} kg</strong></p>
                    <p>📅 Plazo: <strong>{goal['weeks']} semanas</strong> (hasta ~{eta.strftime('%d %b %Y')})</p>
                    <hr style="border-color:#ffffff22; margin:0.8rem 0">
                    <p>📆 Ritmo semanal: <strong>{goal['weekly_kg']} kg/semana</strong></p>
                    <p>🔥 TDEE estimado: <strong>{goal['tdee']} kcal/día</strong></p>
                    <p>🍽️ Calorías objetivo: <strong>{goal['target_calories']} kcal/día</strong></p>
                    <p>⚡ Déficit diario: <strong>{goal['deficit_kcal']} kcal/día</strong></p>
                </div>
                """, unsafe_allow_html=True)

                if goal.get("warning"):
                    st.markdown(f'<div class="warning-box">{goal["warning"]}</div>',
                                unsafe_allow_html=True)

                # Gráfica de proyección
                weeks_list = list(range(goal["weeks"] + 1))
                projected  = [goal["current_weight"] - goal["weekly_kg"] * w for w in weeks_list]
                dates_proj = [datetime.now() + timedelta(weeks=w) for w in weeks_list]
                fig = px.line(x=dates_proj, y=projected,
                              title="📈 Proyección de pérdida de peso",
                              labels={"x":"Fecha","y":"Peso proyectado (kg)"},
                              color_discrete_sequence=["#667eea"])
                fig.add_hline(y=goal["target_weight"], line_dash="dash",
                              line_color="#38ef7d",
                              annotation_text=f"Meta: {goal['target_weight']} kg")
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)",
                                  paper_bgcolor="rgba(0,0,0,0)",
                                  font=dict(family="Space Grotesk"))
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Configura tu meta y agrega al menos un registro de peso para ver el análisis.")


def show_meal_plan_page(user, records):
    st.subheader("🍽️ Plan Alimenticio")

    user = db.get_user_by_username(user["username"])
    bmi_cat = "Normal"
    current_w = None
    if records:
        df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
        latest = df.sort_values("date").iloc[-1]
        bmi_cat, _, _ = get_bmi_category(latest["bmi"])
        current_w = latest["weight"]

    diet = user.get("diet_pref", "Sin preferencia")
    plan = gls.get_meal_plan(bmi_cat, diet)

    st.markdown(f"""
    <div class="goal-card">
        <h3 style="margin:0 0 0.3rem; color:#a5b4fc">{plan['nombre']}</h3>
        <p style="margin:0; opacity:0.8">🎯 {plan['objetivo']}</p>
        <p style="margin:0.3rem 0 0; color:#ffd580">⚡ Calorías: {plan['calorias']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🗓️ Comidas del día")
    for item in plan["dias"]:
        with st.expander(f"🕐 {item['dia']}"):
            for comida in item["comidas"]:
                st.markdown(f"• {comida}")

    st.markdown("### 💡 Tips clave")
    for tip in plan["tips"]:
        st.markdown(f'<div class="tip-box">✅ {tip}</div>', unsafe_allow_html=True)

    # Plan personalizado con IA
    st.divider()
    st.markdown("### 🤖 Plan personalizado con IA")
    st.info("Pide a la IA un plan alimenticio completamente personalizado para tu perfil y metas.")

    goal_summary = {}
    if current_w and user.get("target_weight"):
        goal_summary = gls.get_goal_summary(user, current_w)

    if st.button("✨ Generar plan con IA", use_container_width=False):
        context = ai_chat.build_user_context(user, goal_summary, current_w or 70)
        with st.spinner("La IA está creando tu plan personalizado..."):
            prompt_msgs = [{"role":"user","content":
                f"Crea un plan alimenticio detallado para 3 días completos adaptado a mi perfil. "
                f"Incluye desayuno, almuerzo, merienda y cena con cantidades aproximadas. "
                f"Considera mi preferencia: {diet}, mi categoría IMC: {bmi_cat}, y mis calorías objetivo."}]
            resp = ai_chat.get_response(prompt_msgs, user_context=context)
        st.markdown(resp)


def show_exercise_plan_page(user, records):
    st.subheader("🏋️ Plan de Ejercicio")

    user = db.get_user_by_username(user["username"])
    bmi_cat = "Normal"
    current_w = None
    if records:
        df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
        latest = df.sort_values("date").iloc[-1]
        bmi_cat, _, _ = get_bmi_category(latest["bmi"])
        current_w = latest["weight"]

    activity = user.get("activity_level", "Sedentario")
    plan = gls.get_exercise_plan(bmi_cat, activity)

    st.markdown(f"""
    <div class="goal-card">
        <h3 style="margin:0 0 0.3rem; color:#a5b4fc">{plan['nombre']}</h3>
        <p style="margin:0; opacity:0.8">🎯 {plan['objetivo']}</p>
        <p style="margin:0.3rem 0 0; color:#ffd580">📅 Duración: {plan['semanas']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📅 Rutina semanal")
    total_cal = 0
    for item in plan["rutina"]:
        cal_str = item["calorias"]
        is_rest = cal_str == "—"
        color = "#1a1a2e" if is_rest else "#0d1b2a"
        border = "#ffffff11" if is_rest else "#38ef7d33"
        st.markdown(f"""
        <div style="background:{color}; border:1px solid {border}; border-radius:10px;
                    padding:0.8rem 1.2rem; margin-bottom:0.5rem; display:flex;
                    justify-content:space-between; align-items:center;">
            <span>
                <span class="day-pill">{item['dia']}</span><br>
                <span style="color:#e0e0e0; font-size:0.95rem">{item['actividad']}</span>
            </span>
            <span style="color:#38ef7d; font-weight:600; font-size:0.9rem">{item['calorias']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 💡 Tips del plan")
    for tip in plan["tips"]:
        st.markdown(f'<div class="tip-box">💪 {tip}</div>', unsafe_allow_html=True)

    # Plan personalizado con IA
    st.divider()
    st.markdown("### 🤖 Rutina personalizada con IA")

    goal_summary = {}
    if current_w and user.get("target_weight"):
        goal_summary = gls.get_goal_summary(user, current_w)

    if st.button("✨ Generar rutina con IA", use_container_width=False):
        context = ai_chat.build_user_context(user, goal_summary, current_w or 70)
        with st.spinner("Creando tu rutina personalizada..."):
            prompt_msgs = [{"role":"user","content":
                f"Crea una rutina de ejercicios semanal detallada y progresiva para mi perfil. "
                f"Considera que mi nivel de actividad es '{activity}', mi IMC está en '{bmi_cat}'. "
                f"Incluye nombre del ejercicio, series, repeticiones y tiempo estimado por sesión."}]
            resp = ai_chat.get_response(prompt_msgs, user_context=context)
        st.markdown(resp)


def show_profile_page(user):
    st.subheader("⚙️ Mi Perfil")
    user = db.get_user_by_username(user["username"])

    with st.form("profile_form"):
        c1, c2 = st.columns(2)
        with c1:
            height = st.number_input("Altura (cm)", 100, 250, int(user.get("height_cm", 170)))
            age    = st.number_input("Edad", 10, 100, int(user.get("age") or 25))
            sex    = st.selectbox("Sexo", ["Masculino","Femenino","No especificado"],
                                  index=["Masculino","Femenino","No especificado"].index(
                                      user.get("sex","No especificado")))
        with c2:
            activity = st.selectbox("Nivel de actividad", list(gls.ACTIVITY_MULTIPLIERS.keys()),
                                    index=list(gls.ACTIVITY_MULTIPLIERS.keys()).index(
                                        user.get("activity_level","Sedentario")))
            diet_pref = st.selectbox("Preferencia alimenticia",
                                     ["Sin preferencia","Vegetariano","Vegano","Sin gluten","Sin lactosa"],
                                     index=["Sin preferencia","Vegetariano","Vegano","Sin gluten","Sin lactosa"].index(
                                         user.get("diet_pref","Sin preferencia")))
            target_w  = st.number_input("Peso objetivo (kg)",0.0,300.0,
                                        float(user.get("target_weight") or 0.0),0.5)
            target_wk = st.number_input("Plazo meta (semanas)",1,104,
                                        int(user.get("target_weeks") or 12))

        if st.form_submit_button("💾 Guardar cambios", use_container_width=True):
            tw = target_w if target_w > 0 else None
            db.update_user_profile(user["id"], age, sex, activity, diet_pref, height, tw, target_wk)
            st.session_state.user = db.get_user_by_username(user["username"])
            st.success("✅ ¡Perfil actualizado!")
            st.rerun()


def show_ai_chat_page(user, records):
    st.subheader("🤖 Chat con IA — Asistente de Salud")

    user = db.get_user_by_username(user["username"])
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    current_w = None
    goal_summary = {}
    if records:
        df = pd.DataFrame(records, columns=["id","user_id","weight","bmi","notes","date"])
        current_w = df.sort_values("date").iloc[-1]["weight"]
        if user.get("target_weight"):
            goal_summary = gls.get_goal_summary(user, current_w)

    context = ai_chat.build_user_context(user, goal_summary, current_w or 0)

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Pregúntame sobre tu salud, dieta, ejercicio, meta de peso...")
    if prompt:
        st.session_state.chat_history.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Pensando..."):
                response = ai_chat.get_response(st.session_state.chat_history, user_context=context)
            st.markdown(response)
            st.session_state.chat_history.append({"role":"assistant","content":response})

    if st.session_state.chat_history:
        if st.button("🗑️ Limpiar chat"):
            st.session_state.chat_history = []
            st.rerun()


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    db.init_db()
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if not st.session_state.logged_in:
        show_login_page()
    else:
        show_dashboard()

if __name__ == "__main__":
    main()