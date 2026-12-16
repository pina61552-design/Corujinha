#!/usr/bin/env python3
"""Gera os JSONs dos videos de 1 minuto da semana 07/12 a 13/12 (perfil, Pagina e Shorts do YouTube).
Uso: python3 scripts/gerar_lote.py   (escreve em data/lote_07a13/)"""
import json, os, re
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, 'data', 'lote_07a13'); os.makedirs(OUT, exist_ok=True)
FIN = json.load(open(os.path.join(RAIZ, 'data', 'finais_facebook.json'), encoding='utf-8'))['tipos']
TIPO = {1:'multipla',2:'verdadeiro-falso',3:'niveis',4:'tematico',7:'bandeiras',8:'emojis',13:'quem-sou-eu',14:'relampago'}
MUS = {1:'curiosidade-leve',4:'curiosidade-leve',7:'curiosidade-leve',3:'tensao',13:'tensao',14:'rapida-120bpm',8:'leve-divertida'}
NOMES = {1:'Fácil',2:'Médio',3:'Difícil',4:'Impossível'}
NUM = {1:'um',2:'dois',3:'três',4:'quatro'}
PAL = [('#032a3a','#0f8a96','#04303f','rgba(40,200,210,.20)','rgba(2,30,40,.6)'),
       ('#2a0a3a','#8a2be2','#1d0630','rgba(190,120,255,.20)','rgba(30,5,50,.6)'),
       ('#3a1a05','#e0701a','#2a1203','rgba(255,170,90,.20)','rgba(50,20,2,.6)'),
       ('#062a14','#1faa59','#04200f','rgba(90,230,150,.20)','rgba(2,40,18,.6)'),
       ('#3a0a14','#d6284a','#2a050c','rgba(255,110,140,.20)','rgba(50,5,15,.6)'),
       ('#0a1a3a','#2b6be2','#06122a','rgba(110,160,255,.20)','rgba(5,15,50,.6)')]
COR = ['#F97316','#22D3EE','#FACC15','#10B981','#EC4899','#A855F7']
# ---- conteudo: (modelo, tema, itens) ----
# M1/M3/M4: (pergunta, certa, errada, errada)   M7: (cod, pais, capital, curiosidade, e1, e2)
# M8: (categoria, [emojis], leitura, resposta, e1, e2)   M13: (pista, resposta, e1, e2)   M14: (pergunta, certa, errada)
C = {}
C['P1'] = (1,'Geografia',[("Qual é o maior país da África em área?","Argélia","Sudão","RD Congo"),("Qual é a capital do Canadá?","Ottawa","Toronto","Montreal"),("Qual é o menor país do mundo?","Vaticano","Mônaco","San Marino"),("Qual é o país mais populoso da África?","Nigéria","Etiópia","Egito")])
C['P2'] = (3,'História',[("Quem chegou ao Brasil em 1500?","Cabral","Colombo","Vasco da Gama"),("Em que ano caiu o Muro de Berlim?","1989","1991","1985"),("Qual povo foi liderado por Átila?","Hunos","Mongóis","Otomanos"),("Qual faraó ergueu a Grande Pirâmide?","Quéops","Quéfren","Miquerinos")])
C['P3'] = (4,'Espaço',[("Qual planeta tem o dia mais longo?","Vênus","Mercúrio","Júpiter"),("Qual é a estrela mais próxima depois do Sol?","Próxima Centauri","Sirius","Betelgeuse"),("Qual missão levou o primeiro humano à Lua?","Apollo 11","Apollo 13","Gemini 4"),("Qual lua de Saturno tem atmosfera densa?","Titã","Encélado","Mimas")])
C['P4'] = (7,'Bandeiras',[("be","Bélgica","Bruxelas","Preto, amarelo e vermelho em listras verticais.","Alemanha","Romênia"),("it","Itália","Roma","Verde, branco e vermelho; o México tem um brasão no centro.","México","Irlanda"),("sn","Senegal","Dacar","Tem uma estrela verde no centro.","Mali","Guiné"),("co","Colômbia","Bogotá","A faixa amarela ocupa metade da bandeira.","Equador","Venezuela")])
C['P5'] = (8,'Filmes',[("Filmes",["🚢","🧊"],"Navio, gelo.","Titanic","Avatar","Gladiador"),("Filmes",["🐠","🔍"],"Peixe, lupa.","Procurando Nemo","Moana","Shrek"),("Filmes",["🎈","🏠","👴"],"Balões, casa, velho.","Up","Coco","Valente"),("Filmes",["🧙‍♂️","⚡","👓"],"Mago, raio, óculos.","Harry Potter","Matrix","Merlin")])
C['P6'] = (13,'Animais',[("Tenho três corações e sangue azul.","Polvo","Lula","Água-viva"),("Sou o único mamífero que voa de verdade.","Morcego","Esquilo voador","Colugo"),("Durmo vinte horas por dia e só como eucalipto.","Coala","Panda","Preguiça"),("Sou a ave mais rápida em mergulho.","Falcão-peregrino","Águia-real","Albatroz")])
C['P7'] = (14,'Esportes',[("Quantos anéis tem a bandeira olímpica?","Cinco","Seis"),("Onde foi a Copa do Mundo de 2014?","Brasil","Alemanha"),("Quantos jogadores tem um time de vôlei em quadra?","Seis","Cinco"),("Quanto vale a cesta de longa distância no basquete?","Três pontos","Dois pontos")])
C['P8'] = (1,'Corpo Humano',[("Qual é o osso mais longo do corpo?","Fêmur","Tíbia","Úmero"),("Quantos ossos tem um adulto?","206","212","198"),("Qual órgão produz a insulina?","Pâncreas","Fígado","Rim"),("Qual vitamina o corpo produz com o sol?","Vitamina D","Vitamina C","Vitamina A")])
C['P9'] = (4,'Tecnologia',[("Quem criou o sistema operacional Linux?","Linus Torvalds","Bill Gates","Steve Jobs"),("Qual linguagem foi criada por Guido van Rossum?","Python","Java","PHP"),("Em que ano o iPhone foi lançado?","2007","2005","2009"),("Qual empresa criou o navegador Chrome?","Google","Microsoft","Mozilla")])
C['P10'] = (1,'Química',[("Qual é o símbolo químico do ouro?","Au","Ag","Go"),("Qual gás as plantas absorvem na fotossíntese?","Gás carbônico","Oxigênio","Nitrogênio"),("Qual é o elemento mais leve?","Hidrogênio","Hélio","Lítio"),("Qual é o pH da água pura?","7","5","9")])
C['P11'] = (3,'Física',[("Qual é a unidade de medida da força?","Newton","Joule","Watt"),("Qual cor tem maior comprimento de onda?","Vermelho","Azul","Verde"),("Quem descobriu a radioatividade?","Becquerel","Curie","Rutherford"),("Qual partícula transmite a força eletromagnética?","Fóton","Glúon","Gráviton")])
C['P12'] = (4,'Brasil',[("Qual é o maior estado brasileiro em área?","Amazonas","Pará","Mato Grosso"),("Quem proclamou a independência do Brasil?","Dom Pedro I","Dom João VI","Deodoro"),("Qual é o ponto mais alto do Brasil?","Pico da Neblina","Pico da Bandeira","Monte Roraima"),("Em que ano o Brasil virou república?","1889","1822","1930")])
C['P13'] = (13,'Lugares do Mundo',[("Sou a maior floresta tropical do planeta.","Amazônia","Congo","Taiga"),("Sou o deserto mais árido e fico no Chile.","Atacama","Saara","Gobi"),("Sou a cidade italiana construída sobre canais.","Veneza","Florença","Roma"),("Sou o rio mais longo da Europa.","Volga","Danúbio","Reno")])
C['P14'] = (8,'Países',[("Países",["🗼","🥖"],"Torre, pão.","França","Bélgica","Suíça"),("Países",["🍕","🏛️"],"Pizza, templo.","Itália","Grécia","Espanha"),("Países",["🦘","🏖️"],"Canguru, praia.","Austrália","Nova Zelândia","África do Sul"),("Países",["🐼","🏯"],"Panda, castelo.","China","Japão","Coreia")])
C['P15'] = (1,'Cultura Geral',[("Quantos continentes existem no modelo mais usado?","Sete","Seis","Cinco"),("Qual é o maior planeta do sistema solar?","Júpiter","Saturno","Netuno"),("Quem pintou a Mona Lisa?","Leonardo da Vinci","Michelangelo","Rafael"),("Qual idioma tem mais falantes nativos?","Mandarim","Inglês","Espanhol")])
C['S1'] = (1,'Oceanos e Rios',[("Qual é o rio mais caudaloso do mundo?","Amazonas","Nilo","Congo"),("Qual mar permite flutuar sem esforço?","Mar Morto","Mar Vermelho","Mar Negro"),("Qual é o ponto mais profundo dos oceanos?","Fossa das Marianas","Fossa de Tonga","Mar Egeu"),("Qual é o maior lago de água doce em superfície?","Lago Superior","Lago Vitória","Lago Baikal")])
C['S2'] = (4,'Egito Antigo',[("Como se chamava a escrita dos antigos egípcios?","Hieróglifos","Cuneiforme","Runas"),("Qual rio sustentava a civilização egípcia?","Nilo","Tigre","Eufrates"),("Qual faraó tinha uma máscara de ouro famosa?","Tutancâmon","Ramsés II","Quéops"),("Qual pedra ajudou a decifrar os hieróglifos?","Pedra de Roseta","Pedra Negra","Pedra do Sol")])
C['S3'] = (3,'Ciência',[("Qual é o planeta mais próximo do Sol?","Mercúrio","Vênus","Marte"),("Qual gás compõe a maior parte da atmosfera?","Nitrogênio","Oxigênio","Hélio"),("Qual é o menor osso do corpo humano?","Estribo","Martelo","Rádio"),("Qual é a unidade de capacitância elétrica?","Farad","Henry","Tesla")])
C['S4'] = (1,'Animais',[("Qual é o maior animal do planeta?","Baleia-azul","Elefante","Tubarão-baleia"),("Quantos corações tem um polvo?","Três","Dois","Quatro"),("Qual é o mamífero terrestre mais rápido?","Guepardo","Leão","Antílope"),("Qual ave não voa e vive na Antártida?","Pinguim","Avestruz","Quivi")])
C['S5'] = (8,'Comidas do Brasil',[("Comidas brasileiras",["🫘","🍖"],"Feijão, carne.","Feijoada","Moqueca","Acarajé"),("Comidas brasileiras",["🥥","🐟"],"Coco, peixe.","Moqueca","Feijoada","Vatapá"),("Comidas brasileiras",["🧀","🍞"],"Queijo, pão.","Pão de queijo","Coxinha","Tapioca"),("Comidas brasileiras",["🍫","🥛"],"Chocolate, leite condensado.","Brigadeiro","Beijinho","Cocada")])
C['S6'] = (13,'Cientistas',[("Descobri a lei da gravitação universal.","Newton","Galileu","Kepler"),("Sou a única pessoa com Nobel em duas ciências diferentes.","Marie Curie","Einstein","Pasteur"),("Propus a evolução pela seleção natural.","Darwin","Mendel","Lamarck"),("Aperfeiçoei e comercializei a lâmpada incandescente.","Edison","Tesla","Graham Bell")])
C['S7'] = (14,'Brasil',[("Qual é a capital do Brasil?","Brasília","Rio de Janeiro"),("Qual é o maior bioma brasileiro?","Amazônia","Cerrado"),("Qual cidade é chamada de Cidade Maravilhosa?","Rio de Janeiro","Salvador"),("Em que região fica o Pantanal?","Centro-Oeste","Nordeste")])
C['S8'] = (4,'Revolução Industrial',[("Em qual país começou a Revolução Industrial?","Inglaterra","França","Alemanha"),("Qual energia movia as primeiras fábricas?","Vapor","Eletricidade","Petróleo"),("Qual era o tecido mais produzido nas fábricas?","Algodão","Linho","Seda"),("Qual movimento destruía máquinas de fábricas?","Ludismo","Cartismo","Sindicalismo")])
C['S9'] = (1,'Corpo Humano',[("Quantos litros de sangue tem um adulto?","5 litros","3 litros","8 litros"),("Qual parte do olho controla a entrada de luz?","Íris","Retina","Córnea"),("Qual célula do sangue combate infecções?","Glóbulo branco","Glóbulo vermelho","Plaqueta"),("Quantas câmaras tem o coração humano?","Quatro","Três","Duas")])
C['S10'] = (7,'Bandeiras',[("mc","Mônaco","Mônaco","É quase igual à da Indonésia, mas mais comprida.","Indonésia","Polônia"),("eg","Egito","Cairo","Tem uma águia dourada no centro.","Iraque","Síria"),("ci","Costa do Marfim","Yamoussoukro","É a bandeira da Irlanda ao contrário.","Irlanda","Itália"),("th","Tailândia","Bangkok","A faixa azul do meio é o dobro das outras.","Costa Rica","Rússia")])
C['S11'] = (4,'Literatura Brasileira',[("Quem escreveu Dom Casmurro?","Machado de Assis","José de Alencar","Lima Barreto"),("Quem escreveu A Hora da Estrela?","Clarice Lispector","Cecília Meireles","Rachel de Queiroz"),("Qual livro de Guimarães Rosa é um clássico do sertão?","Grande Sertão: Veredas","Vidas Secas","O Quinze"),("Quem escreveu O Cortiço?","Aluísio Azevedo","Raul Pompeia","Lima Barreto")])
C['S12'] = (3,'Matemática',[("Quanto é doze vezes doze?","144","124","164"),("Qual é a raiz quadrada de 169?","13","14","12"),("Qual é o próximo número primo depois de 23?","29","27","31"),("Quanto é 15 por cento de 240?","36","32","40")])

from ganchos_variados import gancho_v
GANCHOS = {1:("Poucas pessoas acertam as 4 perguntas de {T}. Será que você consegue?","VOCÊ ACERTA TUDO?","Poucas pessoas acertam as 4 perguntas de <b>{T}</b>. Será que você consegue?"),
 2:("Aposto que você erra pelo menos uma de {T}. Prove que estou errado!","APOSTO QUE VOCÊ ERRA","Aposto que você erra <b>pelo menos uma</b> de {T}. Prove que estou errado!"),
 3:("A primeira pergunta de {T} engana muita gente. Será que você cai nela?","PEGADINHA NA 1ª","A primeira pergunta de <b>{T}</b> engana muita gente. Será que você cai nela?"),
 4:("Você tem só 5 segundos por pergunta. Um erro e o desafio acaba!","5 SEGUNDOS. SEM ERROS.","Você tem só <b>5 segundos</b> por pergunta. Um erro e o desafio acaba!"),
 5:("Todo mundo se acha bom em {T}. Vamos ver se você é mesmo?","SERÁ QUE ERRA?","Todo mundo se acha bom em <b>{T}</b>. Vamos ver se você é mesmo?")}
ordem_fin = [t for t in FIN if any(f['fala'] for f in FIN[t])]
def final_fb(k, tema):
    t = ordem_fin[k % len(ordem_fin)]; fr = FIN[t][(k // len(ordem_fin)) % len(FIN[t])]
    return t, fr['fala'].replace('{TEMA}', tema.lower()), fr['ecra'].replace('{TEMA}', tema.upper())

def montar(vid, chave, plataforma, k):
    m, tema, itens = C[chave]; g = (k % 5) + 1; T = tema.lower()
    v = {'video_id': vid, 'tipo': TIPO[m], 'titulo': gancho_v(GANCHOS[g], g, k)[1].capitalize() + ': Quiz de ' + tema, 'tema': tema, 'modelo': m,
         'formato': ['9:16'], 'categoria': 'short', 'duracao_alvo_s': 60, 'lingua': 'pt-AO', 'lingua_ecra': 'pt-BR',
         'voz': 'Kokoro pm_alex', 'musica': MUS.get(m, 'curiosidade-leve'), 'musica_db': -18, 'gancho': g,
         'gancho_texto': gancho_v(GANCHOS[g], g, k)[2].replace('{T}', T), 'gancho_fala': gancho_v(GANCHOS[g], g, k)[0].replace('{T}', T), 'total_perguntas': 4}
    if m == 14: v['voz_velocidade'] = 1.2
    p = PAL[k % len(PAL)]
    v['paleta'] = dict(zip(['a','b','c','vidro','sombra'], p)); v['cor_tema'] = COR[k % len(COR)]
    cont = []
    for i, it in enumerate(itens):
        if m in (1, 3, 4):
            q, ce, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, ce)
            pre = ('Nível %s. ' % NUM[i+1]) if m == 3 else ''
            d = {'pergunta': q, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': pre + q + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': pre + q}
            if m == 3: d['nivel'] = i + 1; d['nome_nivel'] = NOMES[i+1]
        elif m == 7:
            cod, pais, cap, cur, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, pais)
            d = {'imagem': 'assets/bandeiras/%s.png' % cod, 'pais': pais, 'capital': cap, 'curiosidade': cur, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'De que país é esta bandeira? ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'De que país é esta bandeira?'}
        elif m == 8:
            cat, em, leit, res, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, res)
            d = {'categoria': cat, 'emojis': em, 'resposta': res, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'Categoria %s. %s ' % (cat, leit) + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'Categoria %s. %s' % (cat, leit)}
        elif m == 13:
            pista, res, e1, e2 = it; ops = [e1, e2]; pos = (i + k) % 3; ops.insert(pos, res)
            d = {'pistas': [pista], 'resposta': res, 'opcoes': ops, 'correta': 'ABC'[pos], 'tempo': 5,
                 'narracao': 'Quem sou eu? ' + pista + ' ' + ' '.join('%s, %s.' % ('ABC'[j], o) for j, o in enumerate(ops)), 'pergunta_fala': 'Quem sou eu? ' + pista}
        elif m == 14:
            q, ce, e1 = it; pos = (i + k) % 2; ops = [e1]; ops.insert(pos, ce)
            d = {'pergunta': q, 'opcoes': ops, 'correta': 'AB'[pos], 'tempo': 5, 'narracao': '%s A, %s, ou B, %s?' % (q, ops[0], ops[1]), 'pergunta_fala': q}
        cont.append(d)
    v['conteudo'] = cont
    if plataforma == 'youtube':
        v['fecho'] = 'youtube'; v['conclusao_texto'] = 'Gostou? <b>Inscreva-se</b> no canal!'
        v['conclusao_fala'] = 'Gostou do desafio? Inscreva-se no canal e ative o sininho!'
        v['publicacao'] = {'titulo_youtube': (v['titulo'] + ' #Shorts')[:100], 'descricao': 'Quiz de %s em 1 minuto. Será que você acerta tudo? Novo quiz todos os dias.' % tema,
                           'hashtags': ['#quiz', '#shorts', '#culturageral', '#desafio']}
    else:
        t, fala, ecra = final_fb(k, tema); v['final_tipo'] = t; v['conclusao_fala'] = fala; v['conclusao_texto'] = ecra
        v['publicacao'] = {'titulo_youtube': v['titulo'], 'descricao': 'Quiz de %s em 1 minuto. Será que você acerta tudo? Segue o perfil: tem quiz novo todos os dias.' % tema,
                           'hashtags': ['#quiz', '#culturageral', '#desafio', '#' + re.sub(r'\W', '', tema.lower())]}
    if plataforma != 'perfil': v['duracao_livre'] = True; v['duracao_alvo_s'] = 75   # Pagina e YouTube Shorts: 50 a 90 s, nada se encurta
    v['capa'] = {'texto': gancho_v(GANCHOS[g], g, k)[1], 'cor': '#facc15', 'imagem': 'assets/capas/%s.png' % vid}
    return v

lista = []
perf = ['P%d' % i for i in range(1, 16)]; sh = ['S%d' % i for i in range(1, 13)]
for i, ch in enumerate(perf):  lista.append((101 + i, ch, 'perfil', i))
for i, ch in enumerate(sh):    lista.append((121 + i, ch, 'pagina', 15 + i)); lista.append((141 + i, ch, 'youtube', 27 + i))
indice = {}
for n, ch, pl, k in lista:
    vid = 'quiz_%03d' % n; v = montar(vid, ch, pl, k)
    json.dump(v, open(os.path.join(OUT, vid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    indice[vid] = {'plataforma': pl, 'conteudo': ch, 'modelo': C[ch][0], 'tema': C[ch][1]}
json.dump(indice, open(os.path.join(OUT, '_indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(lista), 'videos gerados em', OUT)
