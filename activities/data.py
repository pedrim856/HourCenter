TOTAL_GOAL = 120

CATEGORIES = [
    {
        'id': 'esportes',
        'name': 'Esportes e Atletismo',
        'icon': '🏃',
        'color': '#ef4444',
        'limit_per_year': 40,
        'hours_per_phase': None,
        'desc': 'Treinos e competições esportivas. (Aumenta FORÇA e XP)',
        'stat': 'str'
    },
    {
        'id': 'olimpiadas',
        'name': 'Olimpíadas e Desafios',
        'icon': '🏆',
        'color': '#f59e0b',
        'limit_per_year': None,
        'hours_per_phase': 6,
        'desc': '6h por fase aprovada em olimpíadas. (Aumenta INTELIGÊNCIA e XP)',
        'stat': 'int'
    },
    {
        'id': 'estudos',
        'name': 'Cursos e Estudos',
        'icon': '📚',
        'color': '#3b82f6',
        'limit_per_year': 40,
        'hours_per_phase': None,
        'desc': 'Cursos e grupos de estudo focados em aprendizado. (Aumenta INTELIGÊNCIA e XP)',
        'stat': 'int'
    },
    {
        'id': 'monitoria',
        'name': 'Monitoria e Ensino',
        'icon': '📝',
        'color': '#84cc16',
        'limit_per_year': 40,
        'hours_per_phase': None,
        'desc': 'Monitoria e auxílio pedagógico de colegas. (Aumenta SABEDORIA e XP)',
        'stat': 'wis'
    },
    {
        'id': 'pesquisa',
        'name': 'Pesquisa Científica',
        'icon': '🔬',
        'color': '#10b981',
        'limit_per_year': 40,
        'hours_per_phase': None,
        'desc': 'Projetos de iniciação científica. (Aumenta SABEDORIA e XP)',
        'stat': 'wis'
    },
    {
        'id': 'artes',
        'name': 'Artes e Cultura',
        'icon': '🎭',
        'color': '#d946ef',
        'limit_per_year': None,
        'hours_per_phase': None,
        'desc': 'Teatro, música, eventos e palestras. (Aumenta CARISMA e XP)',
        'stat': 'cha'
    },
    {
        'id': 'social',
        'name': 'Ações Sociais e Grêmio',
        'icon': '🤝',
        'color': '#f43f5e',
        'limit_per_year': None,
        'hours_per_phase': None,
        'desc': 'Ações voluntárias e grêmio estudantil. (Aumenta KARMA e XP)',
        'stat': 'kar'
    },
    {
        'id': 'competicoes',
        'name': 'Competições Técnicas',
        'icon': '⚡',
        'color': '#8b5cf6',
        'limit_per_year': None,
        'hours_per_phase': None,
        'desc': 'Hackathons, torneios de robótica e maratonas. (Aumenta INTELIGÊNCIA e SABEDORIA, dá muito XP)',
        'stat': 'int' # main stat
    },
]

CATEGORY_MAP = {c['id']: c for c in CATEGORIES}

ACHIEVEMENT_DEFS = [
    {'id': 'first-step',  'name': 'Início da Jornada',     'emoji': '🌱', 'desc': 'Registrou a primeira missão'},
    {'id': 'quarter',     'name': 'Aventureiro Inexperiente', 'emoji': '🏃', 'desc': 'Atingiu 30 horas/300 XP (25% da meta)'},
    {'id': 'halfway',     'name': 'Explorador',             'emoji': '🎯', 'desc': 'Atingiu 60 horas/600 XP (50% da meta)'},
    {'id': 'almost',      'name': 'Veterano',               'emoji': '🔥', 'desc': 'Atingiu 90 horas/900 XP (75% da meta)'},
    {'id': 'graduate',    'name': 'MESTRE ACADÊMICO',       'emoji': '🎓', 'desc': 'Completou a meta máxima!'},
    {'id': 'beyond',      'name': 'Além do Limite',         'emoji': '🚀', 'desc': 'Ultrapassou o nível máximo'},
    {'id': 'dedicated',   'name': 'Herói Dedicado',         'emoji': '💎', 'desc': 'Alcançou XP massivo na plataforma'},
    {'id': 'legend',      'name': 'Lenda',                  'emoji': '👑', 'desc': 'Você é uma verdadeira Lenda na escola'},
    {'id': 'olympic',     'name': 'Mente Brilhante',        'emoji': '🥇', 'desc': 'Participou de múltiplas olimpíadas'},
    {'id': 'researcher',  'name': 'O Sábio',                'emoji': '🔭', 'desc': 'Muita experiência em pesquisa e ciência'},
    {'id': 'speaker',     'name': 'Bardo',                  'emoji': '🎤', 'desc': 'Alta participação em eventos e palestras'},
    {'id': 'complete',    'name': 'Polímata',               'emoji': '🌈', 'desc': 'Completou missões em 5 áreas diferentes'},
    {'id': 'documented',  'name': 'Organizado',             'emoji': '📂', 'desc': 'Registrou documentos comprobatórios'},
    {'id': 'year-max',    'name': 'Especialista',           'emoji': '🌟', 'desc': 'Atingiu o limite de xp em uma área específica'},
    {'id': 'hacker',      'name': 'Hacker',                 'emoji': '💻', 'desc': 'Participou de uma competição técnica'},
]
