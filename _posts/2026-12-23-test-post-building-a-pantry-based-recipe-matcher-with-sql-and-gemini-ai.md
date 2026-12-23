---
title: "Test post: Building a Pantry-Based Recipe Matcher with SQL and Gemini AI"
date: 2026-12-23T14:00:57+00:00
description: "Learn how to build a smart recipe matcher using SQL, FastAPI, and Gemini AI to suggest dinners based on the ingredients already in your pantry."
categories:
  - en
tags: ["Python", "SQL", "FastAPI", "Gemini AI", "data engineering"]
life_os_id: 555
---

> **Test post.** This is a test of my publishing pipeline and will be removed shortly. (Updated: this line tests changing a published post.)

It is seven in the evening. There are eggs, rice, and half an onion in the kitchen, and I am hungry enough to be honest about my options. Every recipe site I know starts from the dish: you type "fried rice" and it hands you a list that needs three things you don't have. I wanted the question turned around. Start from the kitchen, and tell me what I can cook with what is already there.

So my personal app (a small self-hosted web app I call Life OS) got a pantry and a "what can I cook?" button. You keep a list of the ingredients you have, press the button, and it goes through your saved recipes. You get back up to ten of them, each with a percentage: how much of that recipe your pantry already covers. A second list underneath has five AI suggestions built from the same pantry, for the nights when your own collection comes up empty.

[OWNER: a screenshot of the results with an example pantry, and what came out on top]

This post is about the first list: how the app decides that a recipe is cookable, why it ranks by share of ingredients you have, and the places where that simple rule gets it wrong. I like this one a lot, because the whole trick is one SQL query, and food is a great subject for data (everyone has an opinion and nobody agrees on what "basic pantry" means).

## Three tables and a very short list

Before any matching can happen, a recipe has to be broken into pieces a database can compare. Think of a recipe card cut into strips: the title on one strip, and each ingredient on its own strip with the quantity written next to it. The app keeps those strips in three tables:

- `recipes` holds the title, the instructions, the times and a few personal fields (rating, favorite, how often I cooked it).
- `ingredients` holds every ingredient exactly once, by a plain lowercase name: "garlic", "rice", "black pepper".
- `recipe_ingredients` connects the two. One row per ingredient per recipe, with the quantity, the unit, a preparation note ("finely diced") and a flag for optional items.

The pantry is even smaller. `pantry_items` is one row per ingredient I have, and that is it. No quantity, no unit, no expiry date. That was a deliberate choice to keep adding things fast, but it has a funny consequence: half an onion and a whole bag of onions are the same row. The app trusts that if onion is on the list, there is enough onion.

## Getting recipes in

My recipes do not come from one big recipe database. I add them one at a time: from a web page, a PDF, a photo of a cookbook page, by typing them in, or by saving one of the AI suggestions. Whatever the source, the ingredient lines go through the same step, and that step is what makes matching possible at all.

Raw ingredient lines are messy. "2 cloves garlic, minced", "minced garlic" and "garlic (about 3 cloves)" are the same ingredient to a cook and three different strings to a database. So each recipe's lines go to a language model (Gemma first, Gemini Flash-Lite if that fails) with one job: split each line into a canonical name, a quantity, a unit, a preparation note, an "is it optional?" flag and a category. The canonical name is then lowercased and looked up in `ingredients`. If it is new, a row gets created.

If both models fail, the recipe is still saved, with its original lines kept aside and a "Try again" button on the recipe page. Until then those lines do not match anything in the pantry.

## The query that answers the evening question

With everything in tables, "what can I cook?" becomes a counting problem. For each recipe, count its ingredients, count how many of them are in the pantry, and divide. Here is the core of it, slightly trimmed from the app:

```sql
SELECT
    r.id,
    COUNT(ri.id) AS total_ingredients,
    SUM(CASE WHEN LOWER(ing.name) IN (:pantry) THEN 1 ELSE 0 END)
        AS matched_ingredients,
    SUM(CASE WHEN LOWER(ing.name) IN (:pantry) THEN 1 ELSE 0 END)
        / COUNT(ri.id) AS match_ratio
FROM recipes r
JOIN recipe_ingredients ri ON ri.recipe_id = r.id
JOIN ingredients ing ON ing.id = ri.ingredient_id
WHERE r.is_archived = 0
GROUP BY r.id
HAVING match_ratio >= :threshold
ORDER BY match_ratio DESC
LIMIT 10;
```

(In the real code `:pantry` is expanded into one placeholder per pantry item, so the names are passed as parameters and never pasted into the SQL.)

The part I like is `SUM(CASE WHEN ... THEN 1 ELSE 0 END)`. It works like a tally sheet: every ingredient row of a recipe gets a 1 if it is in the pantry and a 0 if it is not, and the sum is how many you have. If you filtered the missing ingredients out with a `WHERE` instead, you would lose them before they were counted, and every recipe would look complete. The `HAVING` line then keeps only the recipes that clear the bar, which you pick with a toggle on the page:

- **Relaxed (80%+)**: recipes where I have most ingredients.
- **Exact (100%)**: only recipes I can fully make right now.

The results are sorted by that ratio, best first, and the page shows it as a "pantry match" percentage next to each recipe.

## Ranking by what you have, not by what is popular

The product decision here is small but it is the whole point. The list is not sorted by rating, by how often I cooked something or by what is trending. It is sorted by how close the recipe is to my kitchen tonight. A five-star dish that needs a trip to the store sits below a plain one I can start right now, and on a Tuesday evening that is the order I want.

## Where the simple rule gets it wrong

Building this taught me more about recipes than about SQL. The query is short, and most of its blind spots come from treating every ingredient row the same.

**Salt counts as much as chicken.** There is no special handling for staples. A recipe that needs chicken, rice, salt, pepper and oil scores 60% if salt and pepper are not on my list, even though I would never call that "missing". The pantry page has a row of quick-add buttons for common staples (garlic, olive oil, salt, black pepper, onion, butter, eggs, flour, rice and a few more), so the practical fix today is to add them once and forget about them. A smarter version would count staples separately from the ingredients that really decide a dish.

**Optional is noted, but not used.** The normalizer marks "parsley, if desired" as optional, and the recipe page shows an "optional" tag next to it. The matching query does not look at that flag, though. An optional garnish you do not have pulls the score down exactly like a missing main ingredient. Leaving optional rows out of both counts is a one-line change to the query, and it is on my list.

**Short recipes get punished.** The relaxed bar is a percentage, so the size of the recipe matters. A four-ingredient recipe missing one item scores 75% and never shows up. A ten-ingredient recipe missing two scores 80% and makes the list. Ranking by the number of missing ingredients instead of the share would treat those two the same way, and it is closer to how I think in the kitchen ("I am one thing away").

**Names have to match exactly.** The comparison is a lowercase string match, nothing more. If the pantry says "olive oil" and the recipe says "oil", that is a miss. The normalizer is told to keep names simple, but its own instructions turn "1 can (14 oz) diced tomatoes" into "diced tomatoes", while the quick-add button says "canned tomatoes". Two names, one can. The model gets most of these right, and every one it gets wrong costs a match.

[OWNER: did any of these show up in your own results? A real example of a recipe that ranked too low would be great here.]

## The AI list underneath

The second list on the page comes from Gemini. The app sends it the pantry's ingredient names (and the mood, meal type, servings and occasion if I filled them in) and asks for five recipes where the pantry covers most of the key ingredients, with any important missing item called out. These are not ranked by the query above. They are ideas, and if one looks good I can save it, which sends it through the same ingredient step and into my own collection. From then on, the query can find it like any other recipe.

## What it cannot tell you yet

I want to be clear about the limits. The ranking only knows the recipes I have saved, so a small collection means a short list, and with the exact toggle often an empty one. [OWNER: how many recipes are in your collection, and on what date?] It does not know quantities, so it cannot tell you that half an onion is not enough for a soup that needs three. And it answers one question: what can I make? It does not yet answer the more fun one.

## Where to go next

That more fun question is this: which single ingredient, bought on the way home, would open up the most new recipes? The tables already hold everything needed. For each ingredient I do not have, count the recipes that would cross the bar if I did. I have not built it yet, and I want to fix the staples and optional items first, so the answer is not "salt" every time (duh!).

[OWNER: link to the code on GitHub, if you want to share it]

If you want to try the idea on your own recipes, the query above works on any database that has a recipes table, an ingredients table and a table that joins them. Put your own pantry in the list, and see how few dinners are fully possible tonight.
