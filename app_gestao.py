import ipywidgets as widgets
from IPython.display import display, clear_output
import pandas as pd
import matplotlib.pyplot as plt

# Carrega a base existente ou inicia com os dados atuais
try:
    df = pd.read_excel('relatorio_operacional.xlsx')
except:
    df = pd.DataFrame({
        'Area': ['Faturamento', 'Logistica', 'Atendimento'],
        'Responsavel': ['Ana', 'Carlos', 'Beatriz'],
        'Tempo_Gasto': [45, 120, 30],
        'Meta': [50, 100, 40],
        'Status': ['No Prazo', 'Atrasado', 'No Prazo']
    })

# --- ITEM 1 e 4: Formulário Lateral (Estilo Power Apps) ---
titulo_form = widgets.HTML("<h3>📝 Novo Registro Operacional</h3>")
input_area = widgets.Dropdown(options=['Faturamento', 'Logistica', 'Atendimento', 'Operações'], description='Área:')
input_resp = widgets.Text(placeholder='Nome do responsável', description='Responsável:')
input_tempo = widgets.IntText(value=40, description='Tempo (min):')
input_meta = widgets.IntText(value=50, description='Meta (min):')
btn_adicionar = widgets.Button(description='Registrar Processo', button_style='success', icon='plus')
btn_exportar = widgets.Button(description='Exportar Excel & CSV', button_style='info', icon='download')

form_box = widgets.VBox([titulo_form, input_area, input_resp, input_tempo, input_meta, btn_adicionar, btn_exportar],
                        layout=widgets.Layout(width='35%', padding='15px', border='1px solid #444'))

# --- Área do Painel (KPIs + Gráficos + Tabela) ---
painel_saida = widgets.Output(layout=widgets.Layout(width='65%', padding='15px'))

def atualizar_dashboard():
    global df
    with painel_saida:
        clear_output(wait=True)
        
        # --- ITEM 2 e 5: KPIs e Eficiência no Topo ---
        total = len(df)
        no_prazo = len(df[df['Status'] == 'No Prazo'])
        eficiencia = (no_prazo / total * 100) if total > 0 else 0
        tempo_medio = df['Tempo_Gasto'].mean() if total > 0 else 0
        
        display(widgets.HTML(f"""
        <div style='background-color: #1e1e1e; padding: 15px; border-radius: 8px; border-left: 5px solid #2ecc71; margin-bottom: 15px;'>
            <h2 style='margin:0; color: #fff;'>📊 PAINEL DE KPIs OPERACIONAIS</h2>
            <p style='font-size: 16px; color: #ddd; margin: 8px 0 0 0;'>
                <b>Total de Processos:</b> {total} &nbsp;|&nbsp; 
                <b>Eficiência Geral:</b> <span style='color: #2ecc71;'>{eficiencia:.1f}%</span> &nbsp;|&nbsp; 
                <b>Tempo Médio:</b> {tempo_medio:.1f} min
            </p>
        </div>
        """))
        
        # --- ITEM 3 e 6: Gráficos e Tabela Consolidada ---
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
        
        # Gráfico 1: Status
        cores_status = ['#2ecc71' if s == 'No Prazo' else '#e74c3c' for s in df['Status'].value_counts().index]
        df['Status'].value_counts().plot(kind='bar', ax=ax1, color=cores_status)
        ax1.set_title('Processos por Status')
        ax1.set_ylabel('Quantidade')
        ax1.tick_params(axis='x', rotation=0)
        
        # Gráfico 2: Tempo Médio vs Meta por Área
        df.groupby('Area')[['Tempo_Gasto', 'Meta']].mean().plot(kind='bar', ax=ax2, color=['#3498db', '#f39c12'])
        ax2.set_title('Tempo Médio vs Meta por Área')
        ax2.set_ylabel('Minutos')
        ax2.tick_params(axis='x', rotation=0)
        ax2.grid(axis='y', linestyle='--', alpha=0.5)
        
        plt.tight_layout()
        plt.show()
        
        display(widgets.HTML("<h4>📋 Base Consolidada de Registros</h4>"))
        display(df)

def ao_clicar_adicionar(b):
    global df
    if input_resp.value.strip() == '':
        return
    status_calc = 'No Prazo' if input_tempo.value <= input_meta.value else 'Atrasado'
    novo_registro = pd.DataFrame([{
        'Area': input_area.value,
        'Responsavel': input_resp.value.strip(),
        'Tempo_Gasto': input_tempo.value,
        'Meta': input_meta.value,
        'Status': status_calc
    }])
    df = pd.concat([df, novo_registro], ignore_index=True)
    input_resp.value = ''
    atualizar_dashboard()

def ao_clicar_exportar(b):
    df.to_excel('relatorio_operacional.xlsx', index=False)
    df.to_csv('relatorio_operacional.csv', index=False)
    with painel_saida:
        print("✅ Arquivos 'relatorio_operacional.xlsx' e 'relatorio_operacional.csv' exportados com sucesso!")

btn_adicionar.on_click(ao_clicar_adicionar)
btn_exportar.on_click(ao_clicar_exportar)

# Exibe o sistema completo lado a lado
display(widgets.HBox([form_box, painel_saida]))
atualizar_dashboard()
