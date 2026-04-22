import os
import streamlit as st
from groq import Groq

SYSTEM_PROMPT = """Eres NutriBot, un asistente de salud y bienestar especializado en:
- Control de peso e IMC (Índice de Masa Corporal)
- Nutrición y alimentación saludable adaptada al perfil del usuario
- Rutinas de ejercicio personalizadas
- Motivación y hábitos de vida saludable
- Interpretación de metas de peso y ritmo de pérdida/ganancia

Tienes acceso al perfil completo del usuario incluyendo su peso actual, objetivo, IMC, edad, sexo, nivel de actividad y preferencias alimenticias.

REGLAS:
- Responde SIEMPRE en español
- Sé empático, motivador y científicamente preciso
- Usa emojis moderadamente
- NO des diagnósticos médicos. Para condiciones serias, recomienda consultar un médico
- Respuestas concisas (máx 250 palabras) salvo que pidan más detalle
- Personaliza SIEMPRE con los datos del usuario
- Si el ritmo de pérdida es muy agresivo, advierte amablemente
- Cuando hables de calorías, basa tu respuesta en el TDEE del usuario si está disponible
"""


def get_groq_client():
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def build_user_context(user: dict, goal_summary: dict, current_weight: float) -> str:
    ctx = f"""
PERFIL DEL USUARIO:
- Nombre: {user.get('username')}
- Edad: {user.get('age', 'No especificada')} años
- Sexo: {user.get('sex', 'No especificado')}
- Altura: {user.get('height_cm')} cm
- Peso actual: {current_weight} kg
- Nivel de actividad: {user.get('activity_level', 'No especificado')}
- Preferencia alimenticia: {user.get('diet_pref', 'Sin preferencia')}
"""
    if goal_summary.get("has_goal"):
        ctx += f"""
META DE PESO:
- Peso objetivo: {goal_summary['target_weight']} kg
- Le faltan: {goal_summary['diff_kg']} kg por {goal_summary['direction']}
- Plazo: {goal_summary['weeks']} semanas
- Ritmo necesario: {goal_summary['weekly_kg']} kg/semana
- TDEE estimado: {goal_summary['tdee']} kcal/día
- Calorías objetivo: {goal_summary['target_calories']} kcal/día
- Déficit/superávit: {goal_summary['deficit_kcal']} kcal/día
"""
    else:
        ctx += "\nMETA: No tiene peso objetivo configurado aún.\n"
    return ctx


def get_response(chat_history: list, user_context: str = "") -> str:
    client = get_groq_client()

    if not client:
        return (
            "⚠️ **Chat IA no configurado**\n\n"
            "Para activar el asistente, agrega tu `GROQ_API_KEY` en:\n"
            "- **Local**: `.streamlit/secrets.toml`\n"
            "- **Streamlit Cloud**: Settings → Secrets\n\n"
            "Obtén tu key gratis en [console.groq.com](https://console.groq.com) 🔑"
        )

    system = SYSTEM_PROMPT
    if user_context:
        system += f"\n\n{user_context}"

    messages = [{"role": "system", "content": system}]
    for msg in chat_history[-12:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=600,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        error_str = str(e)
        if "invalid_api_key" in error_str or "401" in error_str:
            return "❌ API key de Groq inválida. Verifica tu configuración."
        elif "rate_limit" in error_str:
            return "⏳ Límite de peticiones alcanzado. Intenta en un momento."
        else:
            return f"❌ Error: {error_str[:120]}"
