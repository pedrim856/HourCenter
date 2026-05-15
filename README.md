# HourCenter 🎓

Sistema de controle de horas complementares para escola técnica.  
Design dark com roxo + **Modo Conquista** dourado ao atingir 120h.

## Stack

- **Backend:** Django 4.2 (Python)
- **Banco de dados:** PostgreSQL
- **Frontend:** Django Templates + CSS/JS puro (sem framework JS)
- **Deploy:** Pronto para Heroku, Railway ou VPS

---

## Setup local

### 1. Pré-requisitos

- Python 3.10+
- PostgreSQL instalado e rodando
- Git

### 2. Clone e ambiente virtual

```bash
git clone <url-do-repo>
cd HourCenter

python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Banco de dados PostgreSQL

Crie o banco:
```sql
CREATE DATABASE hourcenter;
CREATE USER hourcenter_user WITH PASSWORD 'suasenha';
GRANT ALL PRIVILEGES ON DATABASE hourcenter TO hourcenter_user;
```

### 4. Variáveis de ambiente

```bash
cp .env.example .env
# Edite o .env com suas credenciais
```

Conteúdo do `.env`:
```
SECRET_KEY=gere-uma-chave-segura-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=hourcenter
DB_USER=hourcenter_user
DB_PASSWORD=suasenha
DB_HOST=localhost
DB_PORT=5432
```

### 5. Migrations e servidor

```bash
python manage.py migrate
python manage.py runserver
```

Acesse: http://127.0.0.1:8000

---

## Funcionalidades

| Seção | Descrição |
|---|---|
| **Dashboard** | Anel de progresso animado, stats, breakdown por categoria |
| **Atividades** | CRUD completo com filtros por ano e categoria |
| **Documentos** | Gerencia comprovantes em PDF/imagem/Word |
| **Conquistas** | 15 conquistas com progresso visual |
| **Histórico** | Timeline agrupada por mês, busca, exportação |
| **Configurações** | Perfil, tabela cruzada categoria × ano |

### Categorias e limites anuais

| Categoria | Limite/Ano |
|---|---|
| Grupos de Estudo | 40h |
| Olimpíadas | 6h por fase |
| Eventos e Palestras | sem limite |
| Cursos e Capacitações | 40h |
| Pesquisa e Extensão | 40h |
| Visitas Técnicas | 20h |
| Monitoria | 40h |
| Competições Técnicas | sem limite |

### Modo Conquista ✨

Ao atingir 120 horas, o design do site muda de roxo para dourado e novas metas são desbloqueadas.

---

## Estrutura do projeto

```
HourCenter/
├── hourcenter/         # Configurações Django
│   ├── settings.py
│   └── urls.py
├── activities/         # App principal
│   ├── models.py       # Activity, UserProfile, UnlockedAchievement
│   ├── views.py        # Todas as views
│   ├── urls.py
│   ├── forms.py
│   ├── achievements.py # Lógica de conquistas
│   ├── data.py         # Categorias e definições
│   └── admin.py
├── templates/          # HTML templates
├── static/             # CSS + JS
│   ├── css/style.css
│   └── js/app.js
├── media/              # Uploads (gitignored)
├── requirements.txt
└── .env.example
```

---

## Deploy no GitHub

```bash
git init
git add .
git commit -m "Initial commit: HourCenter Django app"
git branch -M main
git remote add origin https://github.com/seu-usuario/hourcenter.git
git push -u origin main
```

## Gerar chave secreta Django

```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## Admin Django

Crie um superusuário para acessar `/admin/`:
```bash
python manage.py createsuperuser
```
