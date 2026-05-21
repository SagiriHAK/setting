# サーバー構築のためのメモ

## Dockerのインストール

[Install url](https://docs.docker.com/engine/install/)

Set up Docker's `apt` repository

```
# Add Docker's official GPG key:
sudo apt-get update
sudo apt-get install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add the repository to Apt sources:
echo \\\\
  "deb \\\[arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \\\\
  $(. /etc/os-release \\\&\\\& echo "${UBUNTU\\\_CODENAME:-$VERSION\\\_CODENAME}") stable" | \\\\
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
```

Install the Docker packages

```
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

## 動作確認

```
# バージョン確認
docker -v

# 動作確認
docker pull hello-world
docker run hello-world
> Hello form Docker!
```

\---

## Dockerの設定

### Dockerfile

Dockerイメージを作成するためのテキストファイル。
Dockerfile内には、基本となるOS、インストールする必要があるソフトウェア、
コピーするファイル・ディレクトリ、開くポート、実行するコマンドなど、
新しいDockerイメージを作成するために必用な指示を記述する。

#### 記述例

```
FROM python:3
USER root

RUN apt-get update
RUN apt-get -y install locales \\\&\\\& localedef -f UTF-8 -i ja\\\_JP ja\\\_JP.UTF-8
ENV LANG ja\\\_JP.UTF-8
ENV LANGUAGE ja\\\_JP:ja
ENV LC\\\_ALL ja\\\_JP.UTF-8
ENV TZ JST-9
ENV TERM xterm

RUN apt-get install -y vim less
RUN pip install --upgrade pip
RUN pip install --upgrade setuptools

RUN python -m pip install jupyterlab
```

#### FROM

Dockerfileの先頭行に記述されるべき命令文。
新たに作成するDockerイメージのベースイメージを指定する。

```
FROM \\\[--platform=<platform>] <image> \\\[AS <name>]
```

or

```
FROM \\\[--platform=<platform>] <image>\\\[:tag] \\\[AS <name>]
```

or

```
FROM \\\[--platform=<platform>] <image>\\\[@<digest>] \\\[AS <name>]
```

#### RUN

Dockerイメージのビルド時にコマンドを実行するための命令文。

```
# Shell form:
RUN \\\[OPTIONS] <command> ...
# Exec form:
RUN \\\[OPTIONS] \\\["<command>", ... ]
```

`RUN`インタラクションは実行ごとに新しいレイヤーを作成し、その上でコマンドを実行する。
`RUN`を多く記述するとイメージのサイズが大きくなり、イメージのビルドに時間がかかるため、レイヤ数は最小限に抑えることが望ましい。



#### CMD

Dockerコンテナが実行されたときにデフォルトで実行するコマンドを定義する。

```
# Exec form:
CMD \\\["executabke", "param1", "param2"]
# Shell form:
CMD command param1 param2
```

`RUN`と`CMD`の違い

* `RUN`はレイヤを作る
* `CMD`はレイヤを作らない
* レイヤは再生可能であり、Dockerは一度ビルドされたレイヤをキャッシュして再利用することができるため、ソフトウェアのインストールやファイルのコピーなどイメージの構築に必用な手順を`RUN`で指示することによりベースイメージにキャッシュさせ覚えさせることで、何度もダウンロードする手間を省ける。

#### COPY

ホスト（ローカル）のファイルやディレクトリをDockerイメージにコピーする。

```

```

\---



# コマンドチートシート

### 起動中のコンテナ一覧

```
docker ps \\\[OPTIONS]
```

* `-a` 全て表示

## Container

### イメージからコンテナ作成\&起動

* `docker image pull`と`docker container create`と`docker container start`を一度に実行するのと同じ

```
docker container run \\\[OPSIONS] IMAGE \\\[COMMAND] \\\[ARG...]
```

* `--name {コンテナ名}` コンテナ名を指定
* `-h {ホスト名}` コンテナのホスト名を指定
* `-e {環境変数名}={値}` 環境変数設定
* `-p {ホストのポート番号}:{コンテナのポート番号}` コンテナのポート番号をホストに公開
* `--volumes-form {コンテナ}` 指定したコンテナと同じボリュームにマウント
* `-dit` デタッチモード(バックグランド起動)
* `-it` インタラクティブなbashを作成(キー入力可)
* `-d` バックグランド実行
* `-rm` コマンド実行完了時、コンテナ破棄
* `-w`  コンテナ内の作業ディレクトリを指定
* `--net` 接続するDockerネットワークを指定

### イメージからコンテナを作成

```
docker container create \\\[OPTIONS] IMAGE \\\[COMMAND] \\\[ARG...]
```

* OPTIONSは`run`コマンドと同様

### コンテナの再起動

```
docker container start \\\[OPTIONS] CONTAINER \\\[CONTAINER...]
```

### コンテナの停止

```
docker container stop \\\[OPTIONS] CONTAINER \\\[CONTAINER...]
```

### コンテナを削除

* 復活はできない

```
docker container rm \\\[OPTIONS] CONTAIER
```

### コンテナを全て停止

```
docker container prune \\\[OPTIONS]
```

### コンテナのログ表示

```
docker container logs \\\[OPTIONS] CONTAINER
```

### コンテナにアタッチ

* Dockerホストの標準入力・出力・エラーストリームを実行中のコンテナにアタッチ
* デタッチする場合は`ctrl + p, ctrl + q`

```
docker container attach \\\[OPTIONS] CONTAINER
```

### コンテナでコマンド実行

* コマンド終了後も、コンテナは稼働し続ける

```
docker container exec \\\[OPTIONS] CONTAINER \\\[COMMAND]
```

* `-it` インタラクティブなbashを作成(キー入力可)
* `-w`  コンテナ内の作業ディレクトリを指定

### コンテナ間のファイルのコピー

* コンテナが停止中でも可
* コンテナは`{CONTAINER}:{PATH}` で指定

```
docker cp \\\[OPTIONS] CONTAINER:SRC\\\_PATH DEST\\\_PATH
docker cp \\\[OPTIONS] SRC\\\_PATH CONTAINER:DEST\\\_PATH
```

### コンテナからイメージ作成

```
docker container commit \\\[OPTIONS] CONTAINER \\\[IMAGE]
```

## Image

