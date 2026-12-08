# Monitor de partículas no ar · ODS 3

Simulação de um monitor de PM2,5 para ambientes internos. O dispositivo e o painel usam duas conexões MQTT. O dispositivo envia leituras e o painel envia comandos para testar o alarme.

## Usando

1. Baixe o arquivo Monitor.html pelo botão de download do GitHub. Abra o arquivo salvo no Chrome ou no Edge com o som ligado.
2. Selecione EMQX e clique em **Conectar MQTT**. Aguarde a confirmação dos dois clientes. Se o servidor estiver indisponível, escolha Mosquitto e conecte novamente.
3. Selecione 40 µg/m³ e espere três leituras. O alarme toca. Mude para 25 na barra e confira se o alarme continua ligado. Volte para 10 para desligar.
4. Clique em **Testar buzzer**. Confira o envio e o recebimento do comando pelo número mostrado no registro.
5. Com o valor em 10, clique em **Medir 4 + 4**. Ao concluir, use **Baixar resultados** para salvar o JSON. Uma nova rodada substitui a tabela.

## Montagem representada

O navegador executa a lógica do dispositivo em JavaScript. A barra define a concentração simulada e o navegador produz o bipe com Web Audio. Não há emulação do processador, leitura do ar ou medição acústica. A troca de mensagens passa por um servidor MQTT.

| Peça de referência | Ligação prevista | Função no simulador |
|---|---|---|
| ESP32-DevKitC V4, WROOM-32 | Wi-Fi integrado, alimentação 5V0 e GND | Processa cada leitura e recebe comandos |
| SEN0177 com adaptador | TXD em IO16, SET em 3V3, VCC em 5 V, GND comum | Fornece o valor de PM2,5 escolhido na tela |
| Buzzer DFR0032 | Sinal em IO25, 3V3 e GND | Emite um bipe de 2 kHz por 200 ms |

Na proposta física, uma fonte regulada de 5 V alimenta a placa e o sensor. O adaptador usa comunicação serial UART a 9.600 bit/s, 8N1. O USB fica desligado durante o uso da fonte externa. O modelo virtual troca os valores diretamente no programa. ( Tudo bem especificado também no PDF com revisão dos componentes e hardwares )

## Comunicação ( Geral mesmo )

O servidor recebe mensagens MQTT 3.1.1 por WebSocket seguro sobre TCP/IP. Os endereços são wss://broker.emqx.io:8084/mqtt e wss://test.mosquitto.org:8081/mqtt. (Ambos são públicos. O programa cria um prefixo aleatório a cada abertura, mostrado na tela. Aas mensagens usam JSON, QoS 0 e não ficam retidas.

| Tópico | Sentiddo | Campos |
|---|---|---|
| ods3/ar/{sessão}/leituras | Dispositivo → painel | id, pm25, alarme |
| ods3/ar/{sessão}/comando | Painel → dispositivo | id, acao igual a bipe |

A classe Cliente abre as conexões, monta os pacotes e espera as confirmações de conexão e inscrição. A função ler processa o valor a cada segundo. Três leituras consecutivas acima de 30 ativam o alarme. Uma abaixo de 20 desativa. Os limites servem ao teste. A função noPainel exibe a leitura recebida. A função naPlaca chama tocar ao receber o comando. A queda de conexão interrompe o processo e exige uma nova conexã

## Medições

A função ensaio alterna quatro leituras e quatro comandos. Durante a rodada, as leituras periódicas ficam "suspensas". A função medir usa performance.now() na mesma página e associa cada evento a um identificador. Para o sensor, o intervalo começa antes da leitura e termina no processamento da mensagem pelo painel. Para o atuador, começa antes do envio do comando e termina após iniciar a saída de áudio virtual.. Se faltar resposta por até uns sete segundos, a rodada é interrompida.

O arquivo resultados-local.json(só clickar em baixar resultado no simulador) reúne os tempos obtidos com o servidor de teste no mesmo computador. Para repetir esse ensaio local com Python 3.11 ou superior, instale a dependência com `python -m pip install websockets==16.0`, execute `python broker_local.py` e acrescente `#local` ao final do endereço do arquivo Monitor.html no navegador. O servidor local implementa apenas os pacotes usados pelo projeto. Para a demonstração pela internet, abra o arquivo normalmente e selecione um dos servidores públicos.
