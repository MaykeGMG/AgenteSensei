import random

class GeradorDeTreino:
    def __init__(self):
        # Banco expandido para preencher tempos longos e garantir dinamismo
        self.banco_exercicios = [
            # Aquecimento / Mobilidade (Custo Baixo, Alto Tempo)
            {"nome": "Corrida leve ou pular corda", "tipo": "aquecimento", "intensidade": "leve", "tempo": 15, "esforco": 2},
            {"nome": "Alongamento Estático e Respiração (Mokuso)", "tipo": "mobilidade", "intensidade": "leve", "tempo": 10, "esforco": 1},
            {"nome": "Alongamento Dinâmico Completo", "tipo": "mobilidade", "intensidade": "leve", "tempo": 10, "esforco": 1},
            
            # Karatê - Katas (Básicos e Avançados)
            {"nome": "Kata: Heian Shodan e Nidan (3x cada)", "tipo": "kata", "intensidade": "leve", "tempo": 10, "esforco": 2},
            {"nome": "Kata: Heian Sandan, Yondan e Godan", "tipo": "kata", "intensidade": "moderada", "tempo": 15, "esforco": 3},
            {"nome": "Kata: Tekki Shodan (Foco na base Kiba Dachi)", "tipo": "kata", "intensidade": "moderada", "tempo": 10, "esforco": 3},
            {"nome": "Kata: Bassai Dai (Execução forte e rápida)", "tipo": "kata", "intensidade": "intensa", "tempo": 10, "esforco": 4},
            {"nome": "Kata: Jion ou Kanku Dai (Foco em resistência)", "tipo": "kata", "intensidade": "intensa", "tempo": 15, "esforco": 5},
            
            # Karatê - Kihon e Kumite
            {"nome": "Kihon: Oi Zuki e Gyaku Zuki (Avance e recue 50x)", "tipo": "kihon", "intensidade": "moderada", "tempo": 10, "esforco": 3},
            {"nome": "Kihon: Chutes (Mae Geri, Mawashi Geri, Yoko Geri - 30 cada)", "tipo": "kihon", "intensidade": "intensa", "tempo": 15, "esforco": 4},
            {"nome": "Kumite: Movimentação (Kizami Zuki + Gyaku Zuki explosivo)", "tipo": "kumite", "intensidade": "intensa", "tempo": 10, "esforco": 4},
            {"nome": "Kumite: Sombra Livre / Bater saco de pancadas", "tipo": "kumite", "intensidade": "intensa", "tempo": 15, "esforco": 5},
            
            # Calistenia / Força
            {"nome": "Calistenia: 3x15 Agachamentos Livres", "tipo": "calistenia", "intensidade": "moderada", "tempo": 8, "esforco": 2},
            {"nome": "Calistenia: 3x10 Flexões Tradicionais", "tipo": "calistenia", "intensidade": "moderada", "tempo": 8, "esforco": 3},
            {"nome": "Calistenia: Prancha Isométrica (3x 1min)", "tipo": "calistenia", "intensidade": "moderada", "tempo": 5, "esforco": 2},
            {"nome": "Calistenia: 4x8 Barras Fixas (Pull-ups)", "tipo": "calistenia", "intensidade": "intensa", "tempo": 12, "esforco": 5},
            {"nome": "Calistenia: 3x10 Flexões Explosivas", "tipo": "calistenia", "intensidade": "intensa", "tempo": 10, "esforco": 4},
            {"nome": "Calistenia: 3x10 Pistol Squats ou Afundo", "tipo": "calistenia", "intensidade": "intensa", "tempo": 10, "esforco": 5},
            {"nome": "Abdominais: Circuito Core (Infra, Supra e Obliquo)", "tipo": "calistenia", "intensidade": "moderada", "tempo": 10, "esforco": 3}
        ]

    def definir_nova_meta_semanal(self):
        print("\n--- NÍVEL DE FOCO DA SEMANA ---")
        print("Escolha o nível de intensidade para os próximos 7 dias:")
        print("1 - Muito Baixo (Semana caótica, quero apenas me mexer um pouco)")
        print("2 - Baixo (Semana cheia, treinos esporádicos)")
        print("3 - Moderado (Equilíbrio entre rotina e treinos)")
        print("4 - Alto (Focado, quero treinar com frequência e evoluir)")
        print("5 - Sensei (Modo Atleta: quero treinos longos e pesados todos os dias)")
        
        try:
            escolha = int(input("Digite o número do seu foco (1 a 5): "))
            if escolha in [1, 2, 3, 4, 5]:
                return escolha
        except ValueError:
            pass
        
        print("Entrada inválida. Definindo Foco Moderado (3) por segurança.")
        return 3

    def _filtrar_exercicios(self, acao_mdp, fadiga):
        candidatos = []
        for ex in self.banco_exercicios:
            if acao_mdp == 1: 
                if ex["intensidade"] == "leve" or (ex["intensidade"] == "moderada" and ex["esforco"] <= 3):
                    candidatos.append(ex)
            elif acao_mdp == 2: 
                if fadiga >= 3:
                    if ex["intensidade"] in ["moderada", "leve"]: candidatos.append(ex)
                else:
                    if ex["intensidade"] in ["moderada", "intensa"]: candidatos.append(ex)
        random.shuffle(candidatos)
        return candidatos

    def montar_ficha(self, acao_mdp, tempo_disponivel, fadiga):
        if acao_mdp == 0:
            return {
                "mensagem": "DIA DE DESCANSO. O corpo cresce na recuperação.",
                "exercicios": [{"nome": "Descanso Total ou Alongamento Livre", "tempo": tempo_disponivel, "esforco": 0}],
                "tempo_total": tempo_disponivel,
                "esforco_total": 0
            }

        candidatos = self._filtrar_exercicios(acao_mdp, fadiga)
        
        # Fórmula de esforço: Considera o tempo. Se tem muito tempo, aumenta o teto de esforço natural.
        teto_esforco_diario = ((6 - fadiga) * 4) + (tempo_disponivel // 15)
        
        ficha_selecionada = []
        tempo_acumulado = 0
        esforco_acumulado = 0

        for ex in candidatos:
            if (tempo_acumulado + ex["tempo"] <= tempo_disponivel) and (esforco_acumulado + ex["esforco"] <= teto_esforco_diario):
                ficha_selecionada.append(ex)
                tempo_acumulado += ex["tempo"]
                esforco_acumulado += ex["esforco"]

        if not ficha_selecionada:
            return {
                "mensagem": "Tempo curto para treino estruturado.",
                "exercicios": [{"nome": "Alongamentos básicos e respiração", "tempo": tempo_disponivel, "esforco": 1}],
                "tempo_total": tempo_disponivel,
                "esforco_total": 1
            }

        return {
            "mensagem": "Treino estruturado com sucesso para o seu estado e tempo atuais!",
            "exercicios": ficha_selecionada,
            "tempo_total": tempo_acumulado,
            "esforco_total": esforco_acumulado
        }