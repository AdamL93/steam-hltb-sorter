from howlongtobeatpy import HowLongToBeat

hltb = HowLongToBeat()
results = hltb.search("Portal")
if results:
    best = max(results, key=lambda x: x.similarity)
    print(f"Portal main story: ~{best.main_story} hours")
else:
    print("No results found")

