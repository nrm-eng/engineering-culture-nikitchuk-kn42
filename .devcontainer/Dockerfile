FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Джерело Yarn у базовому образі має протермінований ключ, і через нього
# apt-get update падає під час встановлення docker-in-docker. Yarn проєкту
# не потрібен, тому джерело прибираю.
RUN rm -f /etc/apt/sources.list.d/yarn.list
