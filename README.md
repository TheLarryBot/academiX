# 🎓 AcademiX — Sistema de Gestión de Extensión Académica

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?style=for-the-badge&logo=flask&logoColor=white)
![HTML](https://img.shields.io/badge/HTML-64.6%25-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

Sistema web para la **gestión de actividades de extensión académica** con IA integrada (Ollama / Anthropic), Dashboard interactivo y exportación de informes en Word.

</div>

---

## 📋 Tabla de Contenidos

- [Descripción](#-descripción)
- [Características](#-características)
- [Tecnologías](#-tecnologías)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Rutas del Sistema](#-rutas-del-sistema)
- [API Endpoints](#-api-endpoints)
- [Estado del Proyecto](#-estado-del-proyecto)
- [Contribuir](#-contribuir)

---

## 📖 Descripción

**AcademiX** es una plataforma web completa para instituciones académicas que permite gestionar, registrar y analizar actividades de extensión. Cuenta con un módulo de inteligencia artificial local (Ollama) para generación de contenido, un dashboard con gráficas interactivas y un sistema de exportación de informes en formato Word.

---

## ✨ Características

- 🔐 **Autenticación segura** con JWT y contraseñas encriptadas con bcrypt
- 📊 **Dashboard interactivo** con gráficas en tiempo real usando Plotly
- 🤖 **IA integrada** con soporte para Ollama (local) y Anthropic Claude
- 📄 **Exportación de informes** en formato Word (.docx) desde plantillas
- 🔍 **Búsqueda avanzada** de actividades con múltiples filtros
- 📁 **Historial de actividades** completo y auditable
- 👥 **Gestión de usuarios** con roles diferenciados
- 📈 **Reportes** visuales y exportables
- 🌐 **API REST** con CORS habilitado para integraciones

---

## 🛠 Tecnologías

### Backend
| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.10+ | Lenguaje principal |
| Flask | 3.0.3 | Framework web |
| Flask-CORS | 4.0.1 | Manejo de CORS |
| PyJWT | 2.8.0 | Autenticación con tokens |
| bcrypt | 4.1.3 | Encriptación de contraseñas |
| python-docx | latest | Generación de informes Word |
| requests | 2.32.3 | Comunicación HTTP con Ollama |
| anthropic | latest | Integración con Claude AI |

### Frontend
| Tecnología | Uso |
|---|---|
| HTML5 / CSS3 | Interfaz de usuario (64.6% del proyecto) |
| JavaScript | Lógica del cliente (4.8%) |
| Plotly.js | Gráficas del dashboard |

### IA & Dashboard
| Tecnología | Versión | Uso |
|---|---|---|
| Streamlit | ≥1.32.0 | Dashboard interactivo |
| Pandas | ≥2.0.0 | Procesamiento de datos |
| Plotly | ≥5.18.0 | Visualizaciones |
| Ollama | local | Modelo de IA local |

---

## 📁 Estructura del Proyecto

```
AcademiX/
├── app.py                          # Punto de entrada principal (Flask)
├── requirements.txt                # Dependencias del proyecto
├── plantilla_informe.docx          # Plantilla para exportar informes Word
├── .gitignore
│
├── backend/                        # Lógica del servidor
│   ├── config.py                   # Configuración (SECRET_KEY, PORT, DEBUG)
│   ├── database.py                 # Inicialización de la base de datos
│   └── routes/
│       ├── auth.py                 # Endpoints de autenticación
│       ├── actividades.py          # CRUD de actividades
│       ├── usuarios.py             # Gestión de usuarios
│       ├── historial.py            # Historial de acciones
│       ├── reportes.py             # Generación de reportes
│       └── ia.py                   # Endpoints de IA
│
├── ia/
│   └── ollama_client.py            # Cliente de Ollama (IA local)
│
├── fronted/                        # Interfaz de usuario
│   ├── pages/
│   │   ├── login/                  # Página de inicio de sesión
│   │   ├── dashboard/              # Dashboard principal
│   │   ├── actividades/            # Listado de actividades
│   │   ├── nueva-actividad/        # Registro de actividades
│   │   ├── busqueda-avanzada/      # Búsqueda con filtros
│   │   ├── generador-ia/           # Generador con IA
│   │   ├── historial/              # Historial de actividades
│   │   ├── reportes/               # Módulo de reportes
│   │   ├── usuarios/               # Gestión de usuarios
│   │   └── configuracion/          # Configuración del sistema
│   ├── css/                        # Estilos globales
│   ├── js/                         # Scripts globales
│   └── img/                        # Recursos de imagen
│
└── docs/                           # Documentación del proyecto
```

---

## ✅ Requisitos Previos

- Python **3.10** o superior
- [Ollama](https://ollama.com) instalado y corriendo (para IA local)
- Base de datos configurada (ver `backend/config.py`)

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/TheLarryBot/AcademiX
cd AcademiX
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
pip install python-docx
```

### 4. Configurar variables de entorno

Edita `backend/config.py` con tus valores:

```python
SECRET_KEY = "tu_clave_secreta"
DEBUG = True
PORT = 5000
# Configuración de base de datos
```

### 5. Iniciar Ollama (IA local)

```bash
ollama serve
ollama pull llama3   # o el modelo que prefieras
```

### 6. Ejecutar la aplicación

```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

---

## 🖥 Uso

| Página | URL | Descripción |
|---|---|---|
| Login | `http://localhost:5000/login` | Inicio de sesión |
| Dashboard | `http://localhost:5000/dashboard` | Panel principal con métricas |
| Actividades | `http://localhost:5000/actividades` | Listado de actividades |
| Nueva Actividad | `http://localhost:5000/nueva-actividad` | Registrar actividad |
| Búsqueda | `http://localhost:5000/busqueda-avanzada` | Filtros avanzados |
| Generador IA | `http://localhost:5000/generador-ia` | Asistente con IA |
| Historial | `http://localhost:5000/historial` | Historial de acciones |
| Reportes | `http://localhost:5000/reportes` | Reportes y exportaciones |
| Usuarios | `http://localhost:5000/usuarios` | Gestión de usuarios |
| Configuración | `http://localhost:5000/configuracion` | Ajustes del sistema |

---

## 🔌 API Endpoints

### Autenticación
```
POST   /api/auth/login
POST   /api/auth/logout
POST   /api/auth/register
```

### Actividades
```
GET    /api/actividades
POST   /api/actividades
PUT    /api/actividades/<id>
DELETE /api/actividades/<id>
```

### Usuarios
```
GET    /api/usuarios
POST   /api/usuarios
PUT    /api/usuarios/<id>
DELETE /api/usuarios/<id>
```

### IA
```
POST   /api/ia/generar
```

### Reportes & Exportación
```
GET    /api/reportes
POST   /export/word          # Exportar informe en Word
```

### Estado del sistema
```
GET    /api/status           # Estado de DB y Ollama
```

---

## 🚧 Estado del Proyecto

| Módulo | Estado |
|---|---|
| Autenticación (Login/JWT) | ✅ Funcionando |
| Dashboard | ✅ Funcionando |
| Listado de Actividades | ✅ Funcionando |
| Búsqueda Avanzada | ✅ Funcionando |
| Generador IA | ✅ Funcionando |
| Historial | ✅ Funcionando |
| Reportes | ✅ Funcionando |
| Exportación Word | ✅ Funcionando |
| Nueva Actividad | ⚠️ En desarrollo |
| Conexión Base de Datos | ⚠️ Por configurar |

---

## 🤝 Contribuir

1. Haz un fork del repositorio
2. Crea tu rama: `git checkout -b feature/nueva-funcionalidad`
3. Haz commit de tus cambios: `git commit -m 'Add: nueva funcionalidad'`
4. Sube la rama: `git push origin feature/nueva-funcionalidad`
5. Abre un Pull Request

---

## 👨‍💻 Autor

**TheLarryBot**
- GitHub: [@TheLarryBot](https://github.com/TheLarryBot)
- YouTube: [@LarryBot](https://youtube.com/@LarryBot)
- TikTok: [@larrybot_](https://tiktok.com/@larrybot_)

---

<div align="center">
  Hecho con ❤️ por TheLarryBot · Colombia 🇨🇴
</div>