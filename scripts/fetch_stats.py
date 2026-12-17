#!/usr/bin/env python3
"""Pull GitHub stats into data/stats.json.  Needs GH_TOKEN (or GITHUB_TOKEN) in the environment.

With a token that belongs to the profile owner, every number is refreshed (private repos included).
With the default Actions token, only the contribution calendar is refreshed (it includes private
contributions when "Include private contributions on my profile" is switched on); the other numbers
keep their last saved values so they never drop to public-only counts.
"""
import datetime as dt, json, os, sys, urllib.request

USER = "RodrigoTR04"
PROJECTS = ["killer-instinct-gold-n64", "goodix-55b4", "detect-dash", "music-library", "cc3dsfs-but-with-a-UI", "pokefinder"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "stats.json")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")


def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def gql(q, **v):
    r = call("https://api.github.com/graphql", {"query": q, "variables": v})
    if r.get("errors"):
        sys.exit(f"GraphQL error: {r['errors']}")
    return r["data"]


def calendar(frm, to):
    d = gql("""query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
      restrictedContributionsCount contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}""",
            u=USER, f=frm, t=to)["user"]["contributionsCollection"]
    days = [(x["date"], x["contributionCount"]) for w in d["contributionCalendar"]["weeks"] for x in w["contributionDays"]]
    return d["contributionCalendar"]["totalContributions"], d["restrictedContributionsCount"], days


def main():
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    today = dt.datetime.now(dt.timezone.utc).date()
    year = today.year
    viewer = gql("{viewer{login}}")["viewer"]["login"]
    owner = viewer.lower() == USER.lower()

    total, restricted, days = calendar(f"{year}-01-01T00:00:00Z", f"{today}T23:59:59Z")
    days = [(d, c) for d, c in days if d <= str(today)]
    if not owner and old.get("year") == year and total < old.get("contrib_year", 0):
        print(f"calendar shows {total} < saved {old['contrib_year']}: private contributions hidden? keeping saved data")
        return
    s = dict(old)
    s.update(year=year, today=str(today), contrib_year=total, days=days)
    streak = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        streak = max(streak, run)
    best = max(days, key=lambda t: t[1])
    s.update(streak=streak, active_days=sum(1 for _, c in days if c), best_day=best[1], best_date=best[0],
             elapsed=len(days))

    created = gql("query($u:String!){user(login:$u){createdAt}}", u=USER)["user"]["createdAt"]
    allt = total
    for y in range(int(created[:4]), year):
        allt += calendar(f"{y}-01-01T00:00:00Z", f"{y}-12-31T23:59:59Z")[0]
    s["contrib_all"] = allt

    if owner:
        u = gql("""query($u:String!){user(login:$u){
          repositories(ownerAffiliations:OWNER,first:100){totalCount nodes{isFork primaryLanguage{name}}}
          pullRequests{totalCount} issues{totalCount}
          repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,REPOSITORY]){totalCount}}}""", u=USER)["user"]
        langs = {}
        for n in u["repositories"]["nodes"]:
            if n["primaryLanguage"] and not n["isFork"]:
                k = n["primaryLanguage"]["name"].upper()
                langs[k] = langs.get(k, 0) + 1
        s.update(repos=u["repositories"]["totalCount"], prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
                 contributed_to=u["repositoriesContributedTo"]["totalCount"],
                 langs=sorted(langs.items(), key=lambda t: (-t[1], t[0]))[:6])
    else:
        print(f"token belongs to {viewer}, not {USER}: keeping saved repo, PR, issue and language counts")

    s["langbytes"] = {r: {k.upper(): v for k, v in call(f"https://api.github.com/repos/{USER}/{r}/languages").items()} for r in PROJECTS}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(s, open(OUT, "w"), indent=1)
    print(f"{year}: {total} contributions ({restricted} private), all time {allt}, streak {streak}, best {best}")


if __name__ == "__main__":
    main()
