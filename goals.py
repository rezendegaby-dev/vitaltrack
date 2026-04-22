"""
goals.py — Lógica de metas, planes alimenticios y de ejercicio
"""

# ── Constantes ──────────────────────────────────────────────────────────────
ACTIVITY_MULTIPLIERS = {
    "Sedentario": 1.2,
    "Ligeramente activo": 1.375,
    "Moderadamente activo": 1.55,
    "Muy activo": 1.725,
    "Extremadamente activo": 1.9,
}

# ── Cálculos ─────────────────────────────────────────────────────────────────

def calc_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Tasa metabólica basal — fórmula Mifflin-St Jeor."""
    if sex.lower() in ("masculino", "hombre", "m"):
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161


def calc_tdee(weight_kg, height_cm, age, sex, activity_level) -> float:
    """Total Daily Energy Expenditure."""
    bmr = calc_bmr(weight_kg, height_cm, age, sex)
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    return round(bmr * multiplier, 0)


def calc_weekly_loss_needed(current_weight: float, target_weight: float, weeks: int) -> float:
    """Kg a perder por semana para alcanzar el objetivo."""
    diff = current_weight - target_weight
    if weeks <= 0:
        return diff
    return round(diff / weeks, 3)


def calc_daily_deficit(weekly_loss_kg: float) -> float:
    """Déficit calórico diario necesario (1 kg grasa ≈ 7700 kcal)."""
    return round((weekly_loss_kg * 7700) / 7, 0)


def get_goal_summary(user: dict, current_weight: float) -> dict:
    """
    Retorna un resumen completo de la meta del usuario.
    """
    target = user.get("target_weight")
    weeks = user.get("target_weeks", 12) or 12

    if not target:
        return {"has_goal": False}

    diff = round(current_weight - target, 2)
    direction = "perder" if diff > 0 else "ganar"
    weekly = calc_weekly_loss_needed(current_weight, target, weeks)
    tdee = calc_tdee(current_weight, user["height_cm"], user.get("age", 25),
                     user.get("sex", "No especificado"), user.get("activity_level", "Sedentario"))
    deficit = calc_daily_deficit(abs(weekly))
    target_calories = round(tdee - deficit if diff > 0 else tdee + deficit, 0)

    # Advertencia si la pérdida es muy agresiva (> 1 kg/semana)
    warning = None
    if abs(weekly) > 1.0:
        warning = f"⚠️ {abs(weekly)} kg/semana es una meta muy agresiva. Lo recomendable es máx. 0.5–1 kg/semana."
    elif abs(weekly) < 0.05:
        warning = "✅ ¡Ya estás muy cerca de tu objetivo!"

    return {
        "has_goal": True,
        "target_weight": target,
        "current_weight": current_weight,
        "diff_kg": abs(diff),
        "direction": direction,
        "weeks": weeks,
        "weekly_kg": abs(weekly),
        "tdee": tdee,
        "deficit_kcal": deficit,
        "target_calories": target_calories,
        "warning": warning,
    }


# ── Planes predefinidos ───────────────────────────────────────────────────────

MEAL_PLANS = {
    "Sin preferencia": {
        "Bajo peso": {
            "nombre": "🍽️ Plan Hipercalórico Balanceado",
            "objetivo": "Aumentar masa muscular y peso de forma saludable",
            "calorias": "+300–500 kcal sobre tu TDEE",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Avena con leche entera + plátano + miel", "2 huevos revueltos", "Jugo de naranja natural"]},
                {"dia": "Almuerzo", "comidas": ["Arroz integral + pollo a la plancha (200g)", "Ensalada con aguacate + aceite de oliva", "Fruta de estación"]},
                {"dia": "Merienda", "comidas": ["Yogur griego + granola + frutos secos"]},
                {"dia": "Cena", "comidas": ["Pasta con atún + verduras salteadas", "Pan integral", "Vaso de leche"]},
            ],
            "tips": ["Come cada 3–4 horas", "Prioriza proteínas en cada comida", "No saltees el desayuno"]
        },
        "Normal": {
            "nombre": "🥗 Plan de Mantenimiento Saludable",
            "objetivo": "Mantener el peso y mejorar la calidad nutricional",
            "calorias": "Tu TDEE exacto",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Tostadas integrales + aguacate + huevo", "Café o té sin azúcar", "Fruta fresca"]},
                {"dia": "Almuerzo", "comidas": ["Ensalada de quinoa + vegetales + proteína magra", "Agua con limón"]},
                {"dia": "Merienda", "comidas": ["Puñado de nueces + manzana"]},
                {"dia": "Cena", "comidas": ["Sopa de verduras + filete de pescado", "Arroz integral pequeño"]},
            ],
            "tips": ["Bebe 2L de agua al día", "Prefiere alimentos sin procesar", "Duerme 7–8 horas"]
        },
        "Sobrepeso": {
            "nombre": "🔥 Plan Déficit Moderado",
            "objetivo": "Pérdida gradual de 0.5 kg/semana",
            "calorias": "TDEE − 500 kcal/día",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Yogur griego bajo en grasa + frutos rojos", "Café negro sin azúcar"]},
                {"dia": "Almuerzo", "comidas": ["Pechuga a la plancha + verduras al vapor", "Ensalada verde con limón (sin aceite)"]},
                {"dia": "Merienda", "comidas": ["1 fruta + infusión sin azúcar"]},
                {"dia": "Cena", "comidas": ["Sopa de verduras sin grasa", "Huevo cocido o pescado blanco"]},
            ],
            "tips": ["Evita ultraprocesados y bebidas azucaradas", "Come despacio y sin distracciones", "Prepara tus comidas con anticipación"]
        },
        "Obesidad": {
            "nombre": "⚕️ Plan Terapéutico Supervisado",
            "objetivo": "Pérdida de peso segura con supervisión médica",
            "calorias": "TDEE − 500–750 kcal (con supervisión)",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Clara de huevo revuelta + espinacas", "Té verde sin azúcar", "1 tostada integral pequeña"]},
                {"dia": "Almuerzo", "comidas": ["Pollo sin piel al horno + brócoli al vapor", "Ensalada de tomate y pepino"]},
                {"dia": "Merienda", "comidas": ["Apio + zanahoria crudos + hummus (2 cdas)"]},
                {"dia": "Cena", "comidas": ["Caldo de verduras desgrasado", "Pescado blanco a la plancha (150g)"]},
            ],
            "tips": ["Consulta a un nutricionista", "Lleva un diario alimenticio", "Reduce sal y azúcar al mínimo"]
        },
    },
    "Vegetariano": {
        "Sobrepeso": {
            "nombre": "🌿 Plan Vegetariano Déficit",
            "objetivo": "Pérdida de peso sin carne",
            "calorias": "TDEE − 500 kcal/día",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Smoothie de espinaca + plátano + proteína vegetal", "Tostada integral + mantequilla de maní"]},
                {"dia": "Almuerzo", "comidas": ["Bowl de lentejas + arroz integral + vegetales", "Ensalada verde"]},
                {"dia": "Merienda", "comidas": ["Hummus + bastones de zanahoria y pepino"]},
                {"dia": "Cena", "comidas": ["Tofu salteado con verduras", "Sopa de miso"]},
            ],
            "tips": ["Asegura proteína completa combinando legumbres + cereales", "Suplementa vitamina B12", "Incluye semillas de chía o lino"]
        },
        "Normal": {
            "nombre": "🌿 Plan Vegetariano Mantenimiento",
            "objetivo": "Mantener peso con dieta plant-based",
            "calorias": "Tu TDEE exacto",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Avena + leche vegetal + frutos secos + berries"]},
                {"dia": "Almuerzo", "comidas": ["Wrap integral + garbanzos + vegetales + tahini"]},
                {"dia": "Merienda", "comidas": ["Yogur vegano + granola"]},
                {"dia": "Cena", "comidas": ["Curry de lentejas + arroz basmati"]},
            ],
            "tips": ["Varía tus fuentes de proteína vegetal", "Incluye alimentos fermentados", "Hidratación constante"]
        },
    },
    "Vegano": {
        "Sobrepeso": {
            "nombre": "🌱 Plan Vegano Déficit",
            "objetivo": "Pérdida de peso 100% plant-based",
            "calorias": "TDEE − 500 kcal/día",
            "dias": [
                {"dia": "Desayuno", "comidas": ["Tostada de pan de centeno + aguacate + tomate", "Batido verde (espinaca + manzana + jengibre)"]},
                {"dia": "Almuerzo", "comidas": ["Ensalada de quinoa + chickpeas + vegetales asados"]},
                {"dia": "Merienda", "comidas": ["Manzana + mantequilla de almendras (1 cda)"]},
                {"dia": "Cena", "comidas": ["Sopa de tomate + lentejas rojas", "Pan integral pequeño"]},
            ],
            "tips": ["Suplementa B12, D3 y omega-3 de algas", "Combina proteínas vegetales", "Ojo con el hierro: consume con vitamina C"]
        },
    }
}

EXERCISE_PLANS = {
    "Sedentario": {
        "Sobrepeso": {
            "nombre": "🚶 Plan Inicio Activo",
            "objetivo": "Crear el hábito del movimiento desde cero",
            "semanas": "8 semanas progresivas",
            "rutina": [
                {"dia": "Lunes", "actividad": "Caminata 20 min a paso moderado", "calorias": "~100 kcal"},
                {"dia": "Martes", "actividad": "Descanso activo (estiramientos 10 min)", "calorias": "~30 kcal"},
                {"dia": "Miércoles", "actividad": "Caminata 25 min + 10 sentadillas", "calorias": "~130 kcal"},
                {"dia": "Jueves", "actividad": "Descanso", "calorias": "—"},
                {"dia": "Viernes", "actividad": "Caminata 30 min", "calorias": "~150 kcal"},
                {"dia": "Sábado", "actividad": "Actividad recreativa (baile, natación, bici)", "calorias": "~200 kcal"},
                {"dia": "Domingo", "actividad": "Descanso total", "calorias": "—"},
            ],
            "tips": ["Comienza despacio, la constancia es lo que importa", "Usa ropa cómoda y calzado adecuado", "Registra tu progreso semana a semana"]
        },
        "Normal": {
            "nombre": "🏃 Plan Activación General",
            "objetivo": "Mejorar condición física general",
            "semanas": "6 semanas",
            "rutina": [
                {"dia": "Lunes", "actividad": "Caminata rápida 30 min", "calorias": "~150 kcal"},
                {"dia": "Martes", "actividad": "Yoga o pilates 30 min", "calorias": "~120 kcal"},
                {"dia": "Miércoles", "actividad": "Circuito en casa: sentadillas, flexiones, abdominales (3x12)", "calorias": "~180 kcal"},
                {"dia": "Jueves", "actividad": "Descanso activo", "calorias": "~30 kcal"},
                {"dia": "Viernes", "actividad": "Trote suave 20 min", "calorias": "~200 kcal"},
                {"dia": "Sábado", "actividad": "Deporte recreativo", "calorias": "~250 kcal"},
                {"dia": "Domingo", "actividad": "Descanso", "calorias": "—"},
            ],
            "tips": ["Calienta siempre 5 min antes", "Aumenta la intensidad gradualmente", "Duerme bien para recuperarte"]
        },
    },
    "Ligeramente activo": {
        "Sobrepeso": {
            "nombre": "💪 Plan Cardio + Fuerza",
            "objetivo": "Quemar grasa y tonificar",
            "semanas": "8 semanas",
            "rutina": [
                {"dia": "Lunes", "actividad": "Cardio HIIT 20 min + abdominales", "calorias": "~300 kcal"},
                {"dia": "Martes", "actividad": "Fuerza tren superior (flexiones, remo, hombros)", "calorias": "~250 kcal"},
                {"dia": "Miércoles", "actividad": "Caminata rápida 40 min", "calorias": "~200 kcal"},
                {"dia": "Jueves", "actividad": "Fuerza tren inferior (sentadillas, lunges, glúteos)", "calorias": "~280 kcal"},
                {"dia": "Viernes", "actividad": "Cardio moderado 30 min", "calorias": "~240 kcal"},
                {"dia": "Sábado", "actividad": "Actividad al aire libre (bici, natación)", "calorias": "~350 kcal"},
                {"dia": "Domingo", "actividad": "Descanso total", "calorias": "—"},
            ],
            "tips": ["Alterna cardio y fuerza para mejores resultados", "Hidratación antes, durante y después", "Considera un entrenador si es posible"]
        },
    },
    "Moderadamente activo": {
        "Normal": {
            "nombre": "🏋️ Plan Rendimiento y Composición",
            "objetivo": "Mejorar composición corporal y rendimiento",
            "semanas": "10 semanas",
            "rutina": [
                {"dia": "Lunes", "actividad": "Fuerza: pecho + tríceps (4x10)", "calorias": "~320 kcal"},
                {"dia": "Martes", "actividad": "Cardio intervalos 30 min", "calorias": "~350 kcal"},
                {"dia": "Miércoles", "actividad": "Fuerza: espalda + bíceps (4x10)", "calorias": "~300 kcal"},
                {"dia": "Jueves", "actividad": "Yoga/movilidad 45 min", "calorias": "~150 kcal"},
                {"dia": "Viernes", "actividad": "Fuerza: piernas + core (4x10)", "calorias": "~380 kcal"},
                {"dia": "Sábado", "actividad": "Deporte o cardio libre 45 min", "calorias": "~400 kcal"},
                {"dia": "Domingo", "actividad": "Descanso activo (estiramientos)", "calorias": "~50 kcal"},
            ],
            "tips": ["Lleva un registro de tus cargas", "Come proteína dentro de los 30 min post-entrenamiento", "Prioriza el sueño para la recuperación muscular"]
        },
    },
}


def get_meal_plan(bmi_category: str, diet_pref: str) -> dict:
    """Retorna el plan alimenticio más adecuado."""
    pref = diet_pref if diet_pref in MEAL_PLANS else "Sin preferencia"
    cat = bmi_category

    # Buscar plan específico
    if cat in MEAL_PLANS.get(pref, {}):
        return MEAL_PLANS[pref][cat]
    # Fallback a Sin preferencia
    if cat in MEAL_PLANS["Sin preferencia"]:
        return MEAL_PLANS["Sin preferencia"][cat]
    return MEAL_PLANS["Sin preferencia"]["Normal"]


def get_exercise_plan(bmi_category: str, activity_level: str) -> dict:
    """Retorna el plan de ejercicio más adecuado."""
    level = activity_level if activity_level in EXERCISE_PLANS else "Sedentario"
    cat = bmi_category

    if cat in EXERCISE_PLANS.get(level, {}):
        return EXERCISE_PLANS[level][cat]

    # Fallback: buscar en todos los niveles
    for lvl_plans in EXERCISE_PLANS.values():
        if cat in lvl_plans:
            return lvl_plans[cat]

    return EXERCISE_PLANS["Sedentario"]["Normal"]
