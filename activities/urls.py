from django.urls import path
from . import views

urlpatterns = [
    path('login/',                        views.login_view,      name='login'),
    path('logout/',                       views.logout_view,     name='logout'),
    path('cadastro/',                     views.register_view,   name='register'),
    
    path('',                              views.dashboard,       name='dashboard'),
    path('atividades/',                   views.activities_list, name='activities'),
    path('atividades/nova/',              views.activity_add,    name='activity_add'),
    path('atividades/<int:pk>/editar/',   views.activity_edit,   name='activity_edit'),
    path('atividades/<int:pk>/excluir/',  views.activity_delete, name='activity_delete'),
    path('documentos/',                   views.documents,       name='documents'),
    path('documentos/<int:pk>/',          views.document_view,   name='document_view'),
    path('documentos/<int:pk>/excluir/',  views.document_delete, name='document_delete'),
    path('conquistas/',                   views.achievements_view, name='achievements'),
    path('historico/',                    views.history,         name='history'),
    path('configuracoes/',                views.settings_view,   name='settings'),
]
