import numpy as np
import json
import os
from sklearn.tree import DecisionTreeClassifier
from gerador_treino import GeradorDeTreino

class AgenteSensei:
    def __init__(self):
        print("Iniciando o Agente Sensei...")
        self.arvore = DecisionTreeClassifier(random_state=42)
        self._treinar_arvore()
        self.gerador = GeradorDeTreino()
        
        # Estruturas do MDP - Dívida agora vai de 0 a 10
        self.estados_divida = list(range(11)) 
        self.estados_fadiga = [0, 1]    
        self.acoes = [0, 1, 2]          
        
        self.valores = {}
        self.politica = {}
        self._resolver_mdp()

        self.arquivo_estado = 'estado_sensei.json'
        self.estado = self._carregar_estado()

    def _carregar_estado(self):
        if os.path.exists(self.arquivo_estado):
            with open(self.arquivo_estado, 'r') as f:
                return json.load(f)
        else:
            return {"dia_atual": 1, "divida_semanal": 4, "meta_definida": False}

    def _salvar_estado(self):
        with open(self.arquivo_estado, 'w') as f:
            json.dump(self.estado, f, indent=4)

    def _treinar_arvore(self):
        # Base de treino atualizada para a escala de fadiga 1 a 10
        X = np.array([
            [2, 60, 0], [4, 45, 0], [6, 30, 0],  # Fadiga Baixa/Média
            [10, 40, 0], [8, 15, 0],             # Fadiga Alta
            [4, 60, 1], [8, 30, 1], [2, 20, 1]   # Fadiga/Dor
        ])
        y = np.array([1, 1, 1, 0, 0, 0, 0, 0])
        self.arvore.fit(X, y)

    def _obter_recompensa(self, divida, fadiga, acao):
        # Se tentar treino pesado estando cansado: Punição severa (Lesão)
        if acao == 2 and fadiga == 1: 
            return -50 
        
        # Se corpo está 100% monta um treino pesado: Recompensa altíssima 
        if acao == 2 and fadiga == 0: 
            return 20  
            
        # Treino leve dá uma base de consistência boa
        if acao == 1: 
            return 8 if fadiga == 1 else 10
            
        # Lógica do Descanso
        if acao == 0:
            if divida == 0 and fadiga == 1:
                return 15 # Descanso extremamente merecido
            elif divida == 0 and fadiga == 0:
                return 5  # Dívida tá paga, pode descansar, mas treinar seria melhor
            else:
                return -(divida * 3) # Punição cresce conforme o tamanho da dívida pendente
                
        return 0

    def _transicao_estado(self, divida, fadiga, acao):
        nova_divida, nova_fadiga = divida, fadiga
        if acao == 0: nova_fadiga = 0
        elif acao == 1: nova_divida = max(0, divida - 1)
        elif acao == 2: nova_divida = max(0, divida - 2)
        return nova_divida, nova_fadiga

    def _resolver_mdp(self, gamma=0.9, iteracoes=100):
        for d in self.estados_divida:
            for f in self.estados_fadiga:
                self.valores[(d, f)] = 0
                self.politica[(d, f)] = 0

        for _ in range(iteracoes):
            novos_valores = self.valores.copy()
            for d in self.estados_divida:
                for f in self.estados_fadiga:
                    melhor_valor = -float('inf')
                    melhor_acao = 0
                    for a in self.acoes:
                        prox_d, prox_f = self._transicao_estado(d, f, a)
                        recompensa = self._obter_recompensa(d, f, a)
                        valor_acao = recompensa + gamma * self.valores[(prox_d, prox_f)]
                        if valor_acao > melhor_valor:
                            melhor_valor = valor_acao
                            melhor_acao = a
                    novos_valores[(d, f)] = melhor_valor
                    self.politica[(d, f)] = melhor_acao
            self.valores = novos_valores

    def processar_dia(self, fadiga_real, tempo, dor):
        divida_atual = self.estado['divida_semanal']
        
        # Mapeamento interno para o MDP: Se fadiga >= 7, MDP entende como cansado (1)
        fadiga_mdp = 1 if fadiga_real >= 7 else 0
        
        print(f"\n[Análise do Agente] -> Fadiga: {fadiga_real}/10 | Tempo: {tempo} min | Dor: {'Sim' if dor == 1 else 'Não'} | Dívida atual: {divida_atual} pts")
        
        diagnostico_arvore = self.arvore.predict([[fadiga_real, tempo, dor]])[0]
        acao_tomada = 0 
        
        if diagnostico_arvore == 0:
            print(">>> DECISÃO (Árvore): Risco detectado (Dor ou Exaustão extrema). Descanso forçado.")
            acao_tomada = 0
        else:
            acao_ideal = self.politica[(divida_atual, fadiga_mdp)]
            acao_tomada = acao_ideal
            
            if acao_tomada == 0:
                print(">>> DECISÃO (MDP): Corpo cansado e metas sob controle. Descanso Estratégico.")
            elif acao_tomada == 1:
                print(">>> DECISÃO (MDP): Treino Leve prescrito. Mantendo a consistência.")
            elif acao_tomada == 2:
                print(">>> DECISÃO (MDP): Treino Intenso! Condições favoráveis para alto desempenho.")

        if acao_tomada == 1:
            self.estado['divida_semanal'] = max(0, self.estado['divida_semanal'] - 1)
        elif acao_tomada == 2:
            self.estado['divida_semanal'] = max(0, self.estado['divida_semanal'] - 2)

        return acao_tomada

    def iniciar_interacao(self):
        print("-" * 50)
        if self.estado['dia_atual'] > 7 or not self.estado.get('meta_definida', False):
            print("🌟 NOVA SEMANA INICIADA!")
            nivel_foco = self.gerador.definir_nova_meta_semanal()
            # Multiplica o foco por 2 para criar uma dívida mais realista e desafiadora
            self.estado['divida_semanal'] = nivel_foco * 2
            self.estado['dia_atual'] = 1
            self.estado['meta_definida'] = True
            self._salvar_estado()
            print(f"🎯 Meta aceita! Sua dívida inicial gerada foi de {self.estado['divida_semanal']} pontos.")
            print("-" * 50)
            
        print(f"📅 DIA DA SEMANA: {self.estado['dia_atual']}/7")
        print(f"🎯 META PENDENTE (Dívida): {self.estado['divida_semanal']} pontos")
        print("-" * 50)
        
        try:
            fadiga_input = int(input("Qual seu nível de fadiga hoje? (1 a 10): "))
            tempo_input = int(input("Quanto tempo livre você tem? (minutos): "))
            dor_str = input("Sente alguma dor articular aguda? (s/n): ").strip().lower()
            dor_input = 1 if dor_str == 's' else 0
            fadiga_input = max(1, min(10, fadiga_input)) 
        except ValueError:
            print("Entrada inválida. Abortando.")
            return

        acao_decidida = self.processar_dia(fadiga_input, tempo_input, dor_input)
        
        print("-" * 50)
        print("📝 MONTANDO SUA FICHA DE TREINO...")
        ficha_do_dia = self.gerador.montar_ficha(acao_decidida, tempo_input, fadiga_input)
        
        print(f"\n{ficha_do_dia['mensagem']}")
        print(f"⏱️ Tempo Estimado: {ficha_do_dia['tempo_total']} min | 🔋 Esforço Calculado: {ficha_do_dia['esforco_total']}")
        print("\nLista de Exercícios:")
        for ex in ficha_do_dia['exercicios']:
            print(f" 🔹 {ex['nome']} ({ex['tempo']} min)")
        
        self.estado['dia_atual'] += 1
        if self.estado['dia_atual'] > 7:
            self.estado['meta_definida'] = False
            
        self._salvar_estado()
        print("-" * 50)
        print("💾 Ficha gerada e estado salvo. Bom treino!")

if __name__ == "__main__":
    agente = AgenteSensei()
    agente.iniciar_interacao()