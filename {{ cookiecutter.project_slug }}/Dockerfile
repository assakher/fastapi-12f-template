ARG DOCKERHUB_PROXY=gitlab.corp.mail.ru/budget/dependency_proxy/containers
ARG PYTHON_IMAGE=python:3.13-slim-bookworm

FROM ${DOCKERHUB_PROXY}/${PYTHON_IMAGE}

EXPOSE 8080

RUN apt-get update \
    && apt-get -y --no-install-recommends upgrade \
    && apt-get clean

WORKDIR /opt/application/

RUN adduser --disabled-password --gecos '' {{ cookiecutter.project_slug }}

COPY requirements.txt /opt/application/
RUN pip install -r requirements.txt \
    && pip cache purge

COPY {% if cookiecutter.include_db -%}alembic.ini{%- endif -%} entrypoint.sh  /opt/application/
COPY app /opt/application/app

USER {{ cookiecutter.project_slug }}:{{ cookiecutter.project_slug }}
ENTRYPOINT [ "./entrypoint.sh"]
