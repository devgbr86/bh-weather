# weather.py — Tutorial de instalacao e uso

Este documento explica como instalar, configurar e usar o `weather.py`,
um programa que roda no terminal e exibe informacoes do tempo em tempo real
para Belo Horizonte, MG.

Nao precisa saber programar para seguir este tutorial.

---

## O que o programa faz

O `weather.py` se conecta a internet, consulta uma API gratuita de meteorologia
e exibe os dados direto no terminal. Voce pode ver:

- temperatura atual
- umidade do ar
- velocidade do vento
- probabilidade de chuva hora a hora
- previsao para os proximos 7 dias

Alem disso, em qualquer tela de consulta voce pode digitar `save` para salvar
os dados exibidos em um arquivo `data.json` na mesma pasta do programa.

Nao e necessario criar conta nem chave de API. A fonte de dados e o Open-Meteo,
um servico publico e gratuito.

---

## O que voce precisa ter instalado

Antes de comecar, verifique se o seu computador tem o seguinte:

**Python 3.8 ou superior**

Para checar, abra o terminal e digite:

```
python --version
```

Se aparecer algo como `Python 3.10.x`, esta ok.
Se der erro ou aparecer uma versao muito antiga, baixe o Python em:
https://www.python.org/downloads/

---

## Instalacao

### 1. Baixe o arquivo

Salve o arquivo `weather.py` em uma pasta no seu computador.
Por exemplo: `C:\projetos\weather\` no Windows ou `~/projetos/weather/` no Mac/Linux.

### 2. Abra o terminal na pasta do projeto

No Windows:
- Abra o Explorador de Arquivos, navegue ate a pasta
- Clique na barra de endereco, digite `cmd` e pressione Enter

No Mac/Linux:
- Abra o Terminal
- Digite `cd ~/projetos/weather` e pressione Enter

### 3. Instale a dependencia

O programa usa uma biblioteca chamada `rich` para deixar o terminal mais legivel.
Instale ela com o seguinte comando:

```
pip install rich
```

Aguarde a instalacao terminar. Aparecera algo como `Successfully installed rich`.

Se o `pip` nao for reconhecido, tente:

```
python -m pip install rich
```

---

## Como rodar

Com o terminal aberto na pasta onde esta o `weather.py`, execute:

```
python weather.py
```

O programa vai iniciar e mostrar o menu principal com os comandos disponiveis.

---

## Comandos disponiveis

Assim que o programa abrir, voce vera uma lista de comandos. Digite o comando
desejado e pressione Enter.

| Comando     | O que faz                                  |
|-------------|--------------------------------------------|
| agora       | mostra um resumo completo do tempo agora   |
| temperatura | exibe so a temperatura atual               |
| umidade     | exibe so a umidade relativa do ar          |
| vento       | exibe so a velocidade do vento             |
| chuva       | probabilidade de chuva hora a hora no dia  |
| previsao    | previsao dos proximos 7 dias               |
| exit        | fecha o programa                           |

Dentro de cada tela de consulta, voce vera as seguintes opcoes no rodape:

| Comando | O que faz                                         |
|---------|---------------------------------------------------|
| back    | volta ao menu principal                           |
| save    | salva os dados exibidos no arquivo data.json      |
| exit    | fecha o programa diretamente                      |

---

## Salvando dados com o comando save

Depois de consultar qualquer informacao, o terminal exibe a opcao `save` no rodape.
Ao digitar `save` e pressionar Enter, o programa salva os dados no arquivo `data.json`
na mesma pasta onde o `weather.py` esta.

Se o salvamento funcionar, aparece uma confirmacao em verde com a consulta realizada,
o nome do arquivo e o horario exato do salvamento.

O arquivo `data.json` acumula todos os registros em ordem cronologica. Cada registro
contem o horario do salvamento, o tipo de consulta, a cidade e os dados exibidos.

Exemplo de um registro salvo no `data.json`:

```json
{
  "salvo_em": "2026-03-30 14:22:41",
  "consulta": "vento",
  "cidade": "Belo Horizonte, MG",
  "dados": {
    "vento_kmh": 17.5
  }
}
```

O arquivo nao e sobrescrito. Cada novo `save` adiciona um novo registro ao final da lista.

---

## Exemplo de uso

```
> agora
```

Resultado esperado (valores variam):

```
  22.8°C   pancadas leves

  umidade      79%
  vento        0.7 km/h
  chuva agora  0.5 mm
```

Em seguida, o rodape exibe:

```
  back  |  save  |  exit
```

Digitando `save`:

```
  dados salvos com sucesso

  consulta   agora
  arquivo    data.json
  horario    30/03/2026 14:22:41
```

---

## O programa precisa de internet?

Sim. O `weather.py` busca os dados em tempo real pela internet.
Se nao houver conexao, ele exibira uma mensagem de erro e voltara ao menu.

---

## A cidade pode ser alterada?

Por padrao o programa esta configurado para Belo Horizonte, MG.
Se quiser mudar a cidade, abra o `weather.py` em qualquer editor de texto
(Bloco de Notas, VS Code, etc.) e edite as tres linhas no inicio do arquivo:

```python
BH_LAT = -19.9167   # latitude da sua cidade
BH_LON = -43.9345   # longitude da sua cidade
CITY   = "Belo Horizonte, MG"  # nome que aparece no topo
```

Para encontrar a latitude e longitude de outra cidade, acesse:
https://www.latlong.net

Substitua os valores e salve o arquivo. Na proxima vez que rodar, os dados
serao da nova cidade.

---

## Erros comuns

**"Missing dependency. Run: pip install rich"**

A biblioteca `rich` nao esta instalada. Execute `pip install rich` no terminal.

**"erro ao buscar dados"**

O programa nao conseguiu se conectar a API. Verifique sua conexao com a internet
e tente novamente.

**"erro ao salvar"**

O programa nao conseguiu gravar o `data.json`. Verifique se a pasta do projeto
tem permissao de escrita.

**"python nao e reconhecido como comando"**

O Python pode nao estar no PATH do sistema. Tente usar `python3` no lugar de
`python`, ou reinstale o Python marcando a opcao "Add Python to PATH" durante
a instalacao.

---

## Arquivos do projeto

| Arquivo      | Descricao                                              |
|--------------|--------------------------------------------------------|
| weather.py   | o programa principal                                   |
| data.json    | criado automaticamente ao usar o comando save          |

---

## Informacoes tecnicas (opcional)

Esta secao e para quem tem curiosidade sobre como o programa funciona por dentro.

- **API usada:** Open-Meteo (https://open-meteo.com) — gratuita, sem autenticacao
- **Dados atuais:** temperatura, umidade, vento, precipitacao e codigo WMO do tempo
- **Previsao:** maxima, minima, soma de chuva e condicao para 7 dias
- **Chuva hora a hora:** probabilidade e volume para as proximas horas do dia
- **Historico local:** data.json armazena uma lista de registros com timestamp, consulta e dados
- **Biblioteca de interface:** `rich` — usada para paineis, tabelas e cores no terminal