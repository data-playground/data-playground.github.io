# Local build of the site with the same Ruby and gem versions as GitHub Pages
# (https://pages.github.com/versions/). Used by _tools/site.sh.
FROM ruby:3.3.4-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential git \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /gems
COPY Gemfile Gemfile.lock ./
RUN gem install bundler -v 2.6.9 --no-document && bundle config set frozen true && bundle install --jobs 4
ENV BUNDLE_GEMFILE=/gems/Gemfile LANG=C.UTF-8 HOME=/tmp
WORKDIR /site
