# ⚖️ VitalTrack — Registro de Peso e IMC con IA

App multiusuario para monitoreo de peso e IMC construida con Streamlit, SQLite y Groq AI.

## ✨ Funcionalidades

- 🔐 **Autenticación** — Login y registro de usuarios con contraseñas hasheadas
- 📊 **Dashboard** — Gráficas interactivas con Plotly (peso, IMC, gauge)
- ➕ **Registro** — Guardar peso con cálculo automático de IMC
- 📈 **Historial** — Tabla filtrable y visualizaciones de progreso
- 🤖 **Chat IA** — Asistente de salud personalizado con Groq (LLaMA 3.3 70B)
- 💾 **SQLite** — Base de datos local, sin configuración externa

## 🚀 Ejecutar localmente

### 1. Clonar e instalar dependencias

```bash
git clone <tu-repo>
cd vitaltrack
pip install -r requirements.txt
```

### 2. Configurar API key de Groq

Crea el archivo `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "gsk_TU_KEY_AQUI"
```

> Obtén tu API key gratis en [console.groq.com](https://console.groq.com)

### 3. Ejecutar

```bash
streamlit run app.py
```

Abre [http://localhost:8501](http://localhost:8501)

---

## ☁️ Desplegar en Streamlit Cloud

### Paso 1 — Subir a GitHub

```bash
git init
git add .
git commit -m "Initial commit - VitalTrack"
git remote add origin https://github.com/TU_USUARIO/vitaltrack.git
git push -u origin main
```

> ⚠️ Verifica que `.gitignore` excluya `secrets.toml` y `*.db`

### Paso 2 — Crear app en Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. Conecta tu cuenta de GitHub
3. Haz clic en **"New app"**
4. Selecciona tu repositorio y el archivo `app.py`
5. Haz clic en **"Deploy"**

### Paso 3 — Configurar Secrets

En Streamlit Cloud:
1. Ve a tu app → **Settings** → **Secrets**
2. Pega:

```toml
GROQ_API_KEY = "gsk_TU_KEY_AQUI"
```

3. Guarda y la app se reiniciará automáticamente ✅

---

## 📁 Estructura del proyecto

```
vitaltrack/
├── app.py              # Aplicación principal Streamlit
├── database.py         # Operaciones SQLite
├── auth.py             # Login y registro con hash
├── ai_chat.py          # Chat con Groq API
├── requirements.txt    # Dependencias
├── .gitignore
└── .streamlit/
    ├── config.toml     # Tema oscuro
    └── secrets.toml    # API keys (NO subir a Git)
```

## 💡 Notas sobre Streamlit Cloud y SQLite

Streamlit Cloud tiene **sistema de archivos efímero** — la base de datos SQLite se resetea en cada redeploy. Para persistencia en producción considera:

- **Streamlit Community Cloud + Google Sheets**: Usar `gspread`
- **PlanetScale** (MySQL serverless gratuito)
- **Supabase** (PostgreSQL gratuito)
- **Railway** + PostgreSQL

Para uso personal/demo, SQLite funciona perfectamente.

## 🛠️ Stack tecnológico

| Componente | Tecnología |
|---|---|
| Frontend | Streamlit |
| Base de datos | SQLite (sqlite3) |
| Gráficas | Plotly |
| Chat IA | Groq API (LLaMA 3.3 70B) |
| Auth | Hashing SHA-256 |
| Deploy | Streamlit Cloud |
