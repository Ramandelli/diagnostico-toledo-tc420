# Diagnóstico — Toledo TC 420

Ferramenta de diagnóstico do **indicador de balança Toledo TC 420** com duas conexões de rede simultâneas — uma para comandos e outra para o stream de peso — permitindo decodificar e acompanhar os frames em tempo real.

## Funcionalidades

- **Duas conexões TCP independentes**: porta de comandos (8881) e stream de peso (8080), cada uma na sua thread com flag de parada
- **Decodificação de frames binários** (STX `0x02`, frame de 16 bytes) com buffer circular e reconexão automática
- **Log de frames em tempo real** com destaque em hex para identificar falhas de comunicação
- Interface dark com geometria fixa e controles de conexão por IP

## Stack

| Camada | Tecnologias |
| --- | --- |
| Linguagem | Python 3 |
| Interface | Tkinter |
| Comunicação | Socket TCP, threads, parsing binário |

## Como rodar

```sh
python "Codigo App Desktop de um Indicador TC 420 Toledo.py"
```
