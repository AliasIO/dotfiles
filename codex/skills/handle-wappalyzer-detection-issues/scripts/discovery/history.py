"""Index open and closed issues and PRs without retaining customer submissions."""

import hashlib
import json
import re
import unicodedata

from . import github as gh


def normalize(text):
    folded = (
        unicodedata.normalize("NFKC", text)
        .casefold()
        .replace("+", "plus")
        .replace("#", "sharp")
    )
    return "".join(ch for ch in folded if ch.isalnum())


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:24]


def title_keys(title):
    title = re.sub(
        r"^(?:(?:technology (?:suggestion|update|request)|suggest(?:ion)?|"
        r"(?:new|add|update|fix|remove|improve)(?: (?:technology|detection)(?: for)?)?)"
        r"(?:\s*[:\-]\s*|\s+))+",
        "",
        title.strip(),
        flags=re.IGNORECASE,
    )
    words = [normalize(w) for w in title.split()[:40]]
    return sorted(
        {
            digest("".join(words[i:j]))
            for i in range(len(words))
            for j in range(i + 1, min(len(words), i + 5) + 1)
            if words[i]
        }
        | {digest(normalize(title))}
    )


class Mentions:
    """Only retain hits on candidate names and domains, never submission text."""

    # Bound the work per starting position even in very long pasted logs.
    host = re.compile(r"(?<![a-z0-9-])(?:[a-z0-9-]{1,63}\.){1,16}[a-z]{2,63}(?![a-z])")
    words = re.compile(r"[^\W_]+")

    def __init__(self, topics):
        self.version = digest(json.dumps(topics, sort_keys=True))
        self.products = {key: digest(key) for key in topics}
        self.prefixes = {key[:i] for key in topics for i in range(1, len(key))}
        self.domains = {}
        for key, domains in topics.items():
            for domain in domains:
                self.domains.setdefault(domain, set()).add(self.products[key])

    def find(self, raw):
        text = unicodedata.normalize("NFKC", raw or "").casefold()
        hits = set()
        for host in self.host.findall(text):
            parts = host.split(".")
            for i in range(min(len(parts) - 1, 6)):
                hits.update(self.domains.get(".".join(parts[i:]), ()))
        words = self.words.findall(text.replace("+", "plus").replace("#", "sharp"))
        for i, word in enumerate(words):
            phrase = word
            for j in range(i, min(i + 6, len(words))):
                if j != i:
                    phrase += words[j]
                if phrase in self.products:
                    hits.add(self.products[phrase])
                if phrase not in self.prefixes:
                    break
        return hits


def discussion(row, matcher):
    hits = matcher.find(row["body"])
    count = 0
    page = row["comments"]
    cursor = None
    while True:
        for comment in page["nodes"]:
            hits.update(matcher.find(comment["body"]))
            count += 1
        if not page["pageInfo"]["hasNextPage"]:
            break
        end = page["pageInfo"]["endCursor"]
        if not end or end == cursor:
            raise RuntimeError("Comment pagination stalled")
        cursor = end
        query = """query($after:String!){
          repository(owner:"wappalyzer",name:"wappalyzer"){
            issueOrPullRequest(number:NUMBER){
              ...on Issue{COMMENTS}
              ...on PullRequest{COMMENTS}
            }
          }
        }""".replace("NUMBER", str(int(row["number"]))).replace(
            "COMMENTS",
            "comments(first:100,after:$after){nodes{body} pageInfo{hasNextPage endCursor}}",
        )
        page = gh.graphql(query, after=cursor)["repository"]["issueOrPullRequest"][
            "comments"
        ]
    if count != row["comments"]["totalCount"]:
        raise RuntimeError("Incomplete discussion for ticket " + str(row["number"]))
    return sorted(hits), count


def refresh(previous, topics, week):
    matcher = Mentions(topics)
    history = {}
    for kind in ("issues", "pullRequests"):
        old = previous.get(kind, {})
        # New leads are live-searched before publication. At the weekly refresh,
        # recheck older discussions too if the set of products or hosts changed.
        if not old.get("topics") or (
            old["week"] != week and old["topics"] != matcher.version
        ):
            old = {}
        items = dict(old.get("items", {}))
        mentions = dict(old.get("mentions", {}))
        comments = dict(old.get("comments", {}))
        last = old.get("updated", "")
        query = """query($after:String) {
            repository(owner:"wappalyzer",name:"wappalyzer"){
              KIND(first:100,orderBy:{field:UPDATED_AT,direction:DESC},after:$after) {
                totalCount nodes{number title updatedAt body
                  comments(first:50){totalCount nodes{body} pageInfo{hasNextPage endCursor}}
                } pageInfo{endCursor hasNextPage}
              }
            }
        }""".replace("KIND", kind)

        def fetch(after, query=query, kind=kind):
            return gh.graphql(query, after=after)["repository"][kind]

        newest = last
        for page in gh.pages(fetch):
            for row in page["nodes"]:
                newest = max(newest, row["updatedAt"])
                if row["updatedAt"] >= last or not last:
                    number = str(row["number"])
                    items[number] = title_keys(row["title"])
                    hits, count = discussion(row, matcher)
                    if hits:
                        mentions[number] = hits
                    else:
                        mentions.pop(number, None)
                    if count:
                        comments[number] = count
                    else:
                        comments.pop(number, None)
            if (
                page["nodes"]
                and page["nodes"][-1]["updatedAt"] < last
                and len(items) == page["totalCount"]
            ):
                break
        if len(items) != page["totalCount"]:
            if old:
                return refresh({}, topics, week)  # Transfer or deletion.
            raise RuntimeError(
                f"{kind} changed during indexing. Retry before publication."
            )
        history[kind] = {
            "updated": newest,
            "items": items,
            "mentions": mentions,
            "comments": comments,
            "topics": old.get("topics", matcher.version),
            "week": week,
        }
    return history


def index(history):
    result = {}
    for section in history.values():
        mentions = section.get("mentions", {})
        for number, keys in section["items"].items():
            for key in set(keys).union(mentions.get(number, ())):
                result.setdefault(key, []).append(int(number))
    return result
