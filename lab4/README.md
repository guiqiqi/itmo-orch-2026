# Lab 4：More Kubernetes



Лабораторная работа включает в себя специально разработанный API для заметок (Flask Notes API) и базу данных PostgreSQL (такие же, как в первой лабораторной работе), развертывание которых организовано с помощью объектов Kubernetes: Deployments, Services, ConfigMaps, Secrets, PersistentVolumeClaims, Init Containers и проб (probes).

В рамках данного эксперимента создаются два объекта Deployment - `notes-api` и `notes-db`, предназначенные для развертывания API-сервиса и базы данных соответственно. API-сервис использует пользовательский образ `notes-api:1.0.0`, собранный на основе файла `lab4/Dockerfile`. В нем предусмотрен инициализирующий контейнер (Init Container) `init-database`, отвечающий за подготовку базы данных, после чего запускается основной контейнер с приложением. Для постоянного хранения данных в Deployment базы данных используется объект PersistentVolumeClaim (PVC) с именем `notes-db-data`, который монтируется по пути `/var/lib/postgresql/data`. API и база данных используют отдельные объекты ConfigMap и Secret: `notes-api-config`, `notes-api-secret`, `notes-db-config` и `notes-db-secret`. Значения для подключения к PostgreSQL продублированы в конфигурации API, поэтому API не обращается к объектам конфигурации PostgreSQL. Каждый Deployment связан с собственным объектом ClusterIP Service; кроме того, для контейнеров настроены пробы (probes) - startup, readiness и liveness, — позволяющие отслеживать состояние контейнеров. Помимо этого, соответствующие ресурсы и поды (Pods) снабжены метками (labels), такими как `lab`, `app.kubernetes.io/part-of` и `app.kubernetes.io/version`, что упрощает их классификацию и управление ими.

## Structure

```text
lab4 namespace

Client
  |
  | HTTP :8000
  v
Service/notes-api
  |
  v
Deployment/notes-api
  |-- Init Container/init-database
  |     `-- python init_db.py
  `-- Container/api
        |-- GET  /health
        |-- GET  /ready
        |-- GET  /notes
        `-- POST /notes
              |
              | PostgreSQL :5432
              v
        Service/notes-db
              |
              v
        Deployment/notes-db
              |
              `-- PVC/notes-db-data
```

В рамках развертывания `notes-api` первым запускается процесс `init-database`, который ожидает появления доступа к экземпляру PostgreSQL, чтобы создать таблицу `notes`. Основной контейнер API запускается только после успешного завершения этой инициализации. API обращается к базе данных через службу `notes-db`, а данные PostgreSQL записываются в PVC (Persistent Volume Claim) с названием `notes-db-data`.

## Ресурсы Kubernetes

### Конфигурация и учетные данные

- `ConfigMap/notes-api-config` содержит адрес и порт API, адрес и порт базы данных, ее название, а также параметры повторных попыток инициализации.
- `Secret/notes-api-secret` содержит собственную копию учетных данных `POSTGRES_USER` и `POSTGRES_PASSWORD` для API и Init Container.
- `ConfigMap/notes-db-config` содержит имя базы данных PostgreSQL.
- `Secret/notes-db-secret` хранит учетные данные `POSTGRES_USER` и `POSTGRES_PASSWORD` для PostgreSQL.

### База данных

- `Deployment/notes-db` использует публичный образ `postgres:16.4-alpine`.
- `Service/notes-db` открывает доступ к порту 5432 через DNS-имя `notes-db`.
- Ресурс PVC (PersistentVolumeClaim) с именем `notes-db-data` запрашивает 1 ГБ (1Gi) дискового пространства и монтируется в директорию данных PostgreSQL с режимом доступа `ReadWriteOnce`.
- В Deployment используется стратегия развертывания `Recreate`, чтобы предотвратить одновременную запись в один и тот же PVC (с режимом `ReadWriteOnce`) из нескольких подов базы данных.
- Для проверок состояния (startup, readiness и liveness probes) в PostgreSQL используется команда `pg_isready`.

### API

- `Deployment/notes-api` использует пользовательский образ `notes-api:1.0.0`.
- Init-контейнер (инициализирующий контейнер), использующий тот же образ, выполняет скрипт `python init_db.py`: он ожидает готовности базы данных (с механизмом повторных попыток) и создает необходимые таблицы.
- Основной контейнер запускается с UID/GID `10001`, запрещает повышение привилегий, отключает все возможности (Linux capabilities) и использует корневую файловую систему в режиме «только для чтения» (read-only).
- Проверки startup и liveness обращаются к эндпоинту `/health`, а проверка readiness — к эндпоинту `/ready`.
- `Service/notes-api` открывает доступ к порту 8000 через DNS-имя `notes-api`.

### Метки (Labels) и селекторы

Все рабочие нагрузки (workloads) используют следующие стандартные метки:

- `app.kubernetes.io/name`: название приложения.
- `app.kubernetes.io/component`: компонент системы (`api` или `database`).
- `app.kubernetes.io/part-of`: система, к которой относится компонент (`notes-platform`). - `app.kubernetes.io/version`: версия компонента.
- `lab`: номер эксперимента (`4`). Селекторы в объектах Deployment и Service учитывают только стабильные метки `app.kubernetes.io/name` и `app.kubernetes.io/component`; остальные метки используются для выполнения запросов, группировки и операционных задач.

## Environment

Для этой проверки используются:

- Minikube `v1.39.0`
- Kubernetes `v1.37.0`
- containerd `2.3.4`
- Docker client `29.8.2`

## Сборка и развертывание

Запуска Minikube:

```bash
minikube start --driver=docker
```

Создание пользовательских образов в среде выполнения контейнеров Minikube:

```bash
minikube image build -t notes-api:1.0.0 lab4
```

Создание ресурсы в порядке их зависимости:

```bash
kubectl apply -f lab4/kubernetes/namespace.yml \
  -f lab4/kubernetes/api-configmap.yml \
  -f lab4/kubernetes/api-secret.yml \
  -f lab4/kubernetes/postgres-configmap.yml \
  -f lab4/kubernetes/postgres-secret.yml \
  -f lab4/kubernetes/postgres-pvc.yml \
  -f lab4/kubernetes/postgres-deployment.yml \
  -f lab4/kubernetes/postgres-service.yml \
  -f lab4/kubernetes/api-deployment.yml \
  -f lab4/kubernetes/api-service.yml
```

Ожидается завершение двух развертываний:

```bash
kubectl rollout status deployment/notes-db -n lab4 --timeout=180s
kubectl rollout status deployment/notes-api -n lab4 --timeout=180s
```

## Проверка

Проверить состояние ресурса:

```bash
kubectl get configmaps,secrets,persistentvolumeclaims,services,deployments,pods -n lab4 -o wide
```

Убедиться, что Init-контейнер завершил работу, а основной API-контейнер готов:

```bash
kubectl get pods -n lab4 \
  -l app.kubernetes.io/name=notes-api \
  -o jsonpath='{range .items[*]}Pod: {.metadata.name}{"\n"}Init statuses: {.status.initContainerStatuses[*].name}={.status.initContainerStatuses[*].state.terminated.reason}{"\n"}API container: {.status.containerStatuses[*].name}={.status.containerStatuses[*].ready}{"\n"}{end}'
```

Просмотр журналов определения и инициализации зонда:

```bash
kubectl describe pod -n lab4 -l app.kubernetes.io/name=notes-api
kubectl logs -n lab4 deployment/notes-api -c init-database
```

Перенаправить сервис `notes-api` на локальный порт:

```bash
kubectl port-forward -n lab4 service/notes-api 8000:8000
```

Проверено на другом терминале:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready

curl -X POST http://127.0.0.1:8000/notes \
  -H "Content-Type: application/json" \
  -d '{"message":"PVC persistence check"}'

curl http://127.0.0.1:8000/notes
```

```json
{"service":"notes-api","status":"ok"}
{"database":"ok","status":"ready"}
```

В ходе этого эксперимента была сохранена заметка «PVC persistence check», после чего под (Pod) с PostgreSQL был удален. Объект Deployment автоматически создал новый под, к которому был повторно подключен том PVC. В результате эндпоинт `/notes` по-прежнему возвращал ту же самую запись — это доказывает, что данные не хранились во временной (эфемерой) файловой системе пода.

Воспроизведение эксперимента:

```bash
kubectl delete pod -n lab4 -l app.kubernetes.io/name=postgres
kubectl wait --for=condition=Ready pod \
  -n lab4 \
  -l app.kubernetes.io/name=postgres \
  --timeout=120s

curl http://127.0.0.1:8000/notes
```

Ресурсы, развертывания и состояние подов:

![Kubernetes 资源与 Pod 状态](screenshots/resources-and-pods.png)

Конфигурация Init-контейнеров, логирования и проверок (probes):

![Init Container、日志与探针配置](screenshots/init-container-and-probes.png)

Тестирование API и проверка сохранности данных после пересоздания пода PostgreSQL:

![API and PVC](screenshots/api-and-persistence.png)
