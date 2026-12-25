#!/usr/bin/env bash
# check-private.sh fails when a commit you would push tracks an ignored file or contains a term from .private-words.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

terms=$(mktemp)
trap 'rm -f "$terms"' EXIT
if [[ -f .private-words ]]; then
  grep -v -e '^[[:space:]]*#' -e '^[[:space:]]*$' .private-words | sed 's/[[:space:]]*$//' > "$terms" || true
fi
if [[ ! -s $terms ]]; then
  echo "check-private: .private-words lists no term. Run uv run podcast.py init, then add your private terms." >&2
  exit 1
fi

if [[ -d .jj ]]; then
  scope="jj revset ::(@ | bookmarks()) ~ ::remote_bookmarks()"
  commits=$(jj log --no-graph -r '::(@ | bookmarks()) ~ ::remote_bookmarks() ~ root()' -T 'commit_id ++ "\n"')
else
  scope="git HEAD and local branches, minus commits already on a remote"
  commits=$(git rev-list HEAD --branches --not --remotes)
fi
if [[ -z $commits ]]; then
  echo "check-private: no commit to check"
  exit 0
fi

findings=$(
  for commit in $commits; do
    short=${commit:0:12}
    files=$(git ls-tree -r --name-only "$commit")
    git check-ignore --no-index --stdin <<< "$files" | sed "s|^|$short: tracks ignored file |" || true
    grep -i -F -f "$terms" <<< "$files" | sed "s|^|$short: private term in file name |" || true
    git log -1 --format='author %an <%ae>%ncommitter %cn <%ce>%n%B' "$commit" |
      grep -i -F -f "$terms" | sed "s|^|$short: private term in commit metadata: |" || true
  done
  # shellcheck disable=SC2086
  git grep -n -i -F -f "$terms" $commits -- | sed -E 's|([0-9a-f]{12})[0-9a-f]{28}:|\1: private term in |' || true
)

count=$(wc -l < "$terms" | tr -d ' ')
revisions=$(wc -w <<< "$commits" | tr -d ' ')
if [[ -n $findings ]]; then
  echo "$findings"
  echo "check-private: FAILED, $(wc -l <<< "$findings" | tr -d ' ') finding(s) in $revisions commit(s) of $scope" >&2
  exit 1
fi
echo "check-private: ok, $revisions commit(s) of $scope track no ignored file and none of $count private terms"
