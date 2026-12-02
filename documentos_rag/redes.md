# Redes Informáticas - Fundamentos y Protocolos

## Modelo OSI vs TCP/IP
- El modelo OSI divide la comunicación en 7 capas: Física, Enlace de datos, Red, Transporte, Sesión, Presentación y Aplicación.
- La suite TCP/IP suele agruparse en 4 o 5 capas: Acceso a red / Enlace, Internet (Red), Transporte y Aplicación.
- En la capa de Enlace de datos (Capa 2) operan switches y direcciones MAC; en la capa de Red (Capa 3) operan routers y direcciones IP.

## TCP vs UDP
- TCP es orientado a conexión, confiable, garantiza orden de entrega, control de flujo y control de congestión. Utiliza three-way handshake (SYN, SYN-ACK, ACK) y retransmisión ante pérdidas.
- UDP es no orientado a conexión y sin garantía de entrega ni orden. Prioriza baja latencia y menor sobrecarga; se usa en streaming, gaming en tiempo real, DNS o VoIP.

## Subnetting, Routing y DNS
- Una máscara de subred separa la porción de red de la porción de host en una dirección IP.
- En IPv4 con CIDR, un bloque /30 tiene 4 direcciones totales (2 bits de host: $2^2 = 4$), de las cuales 2 son utilizables para hosts, una es dirección de red y otra de broadcast.
- El ruteo define el próximo salto (next-hop) para llevar paquetes entre redes distintas mediante tablas de ruteo o protocolos de enrutamiento (OSPF, BGP).
- DNS traduce nombres de dominio a direcciones IP (registros A, AAAA, CNAME, MX, NS) mediante consultas recursivas e iterativas y sistemas de caché con TTL.

## Criterios de Evaluación en Entrevistas
- Un buen candidato distingue cuándo priorizar consistencia/confiabilidad (TCP) frente a latencia (UDP).
- Al analizar retardos o ancho de banda, debe explicitar qué variables influyen (latencia de propagación, transmisión, procesamiento y encolamiento, tamaño de paquete, pérdida) y qué supuestos asume si el enunciado no los especifica.