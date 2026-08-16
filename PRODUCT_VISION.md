# Treasure Hunter — Product and Experience Vision

## Purpose

Treasure Hunter is a read-only financial exploration experience in which the
user becomes the captain of a treasure-hunting expedition across the Base
ecosystem.

The product combines two layers:

1. A cinematic pirate-adventure layer that creates curiosity, progression,
   discovery, and emotional engagement.
2. A serious analytical layer that presents liquidity-pool data, portfolio
   health, risk evidence, costs, fee capture, range conditions, and historical
   observations clearly and honestly.

The pirate world is not decoration placed around a conventional dashboard. It
is the interface through which the user discovers, investigates, and
understands financial information.

## Core fantasy

The user is a pirate captain and financial explorer who:

- sails through an archipelago representing the Base ecosystem;
- visits islands associated with different risk conditions;
- receives missions and expedition objectives;
- discovers hidden liquidity-pool treasures;
- investigates evidence before pursuing an opportunity;
- protects the treasure already held in the portfolio;
- decides whether to investigate, watch, or leave an opportunity.

The intended feeling is:

> I am sailing through unknown waters, looking for hidden financial treasures
> while protecting the treasure I already own.

## North-star experience

Treasure Hunter should feel like a cinematic pirate-adventure interpretation
of financial exploration. Liquidity pools are hidden treasures, portfolio
management is an expedition, and risk analysis helps the captain determine
whether a treasure deserves further investigation or whether it is safer to
sail away.

The experience can evoke the atmosphere of grand pirate-adventure films—ships,
islands, maps, storms, ancient ruins, mysterious signals, and dramatic
discoveries—while maintaining its own original visual identity.

## Core experience loop

```text
The captain opens Treasure Hunter
        ↓
sees the archipelago and their ship
        ↓
receives a mission or spots a treasure
        ↓
sails toward the relevant island
        ↓
investigates the pool and its risks
        ↓
reviews evidence and possible rewards
        ↓
chooses Fight for Treasure, Wait, or Leave
        ↓
records the decision in the Captain's Log
```

These decisions are analytical workflow states. They do not sign transactions,
move capital, or represent guaranteed investment outcomes.

## The world map

The primary dashboard is a living nautical world rather than a collection of
disconnected cards.

The map may include:

- a player ship and visible sailing routes;
- islands and smaller unexplored locations;
- clouds, waves, mist, birds, storms, and moving light;
- compass markings and map coordinates;
- mission markers and treasure signals;
- environmental warnings;
- hidden or partially revealed regions;
- ports, ruins, towers, caves, volcanoes, and treasure sites.

Financial summaries remain clearly readable around the world. The map is the
visual and navigational centerpiece, not a background image behind the data.

## Islands and risk

### Green Island — Safe Harbor

Green Island represents calmer waters and lower-risk positions.

Its visual language may include:

- lush vegetation;
- clear water and gentle waves;
- safe ports and maintained towers;
- warm daylight;
- stable buildings and visible paths.

### Yellow Island — Golden Cove

Yellow Island represents opportunities requiring additional attention.

Its visual language may include:

- golden terrain and dry vegetation;
- ruins, watchtowers, and uncertain paths;
- changing weather or stronger tides;
- partially hidden treasure signals;
- visual tension without hostility.

### Red Island — Ember Peak

Red Island represents dangerous waters, higher volatility, and elevated risk.

Its visual language may include:

- volcanic terrain and dark rock;
- lava glow, smoke, and rougher water;
- damaged towers or abandoned structures;
- storm clouds and warning beacons;
- warm red highlights without making the interface unreadably dark.

The islands must belong to the same visual universe and should feel like real
locations that can contain positions, missions, events, and discoveries.

## Treasure opportunities

When the analytical backend detects an interesting pool, a treasure may appear
on an island.

Possible visual signals include:

- a glowing treasure chest;
- a column of light or magical beacon;
- a map marker labelled `Treasure Spotted`;
- a new route drawn from the player's ship;
- a message delivered to the captain;
- a cave, ruin, or tower becoming active;
- an island changing state as new evidence arrives.

Before making a decision, the user can inspect:

- pool and protocol;
- chain and pair;
- observed fee capture;
- full-cycle costs;
- break-even conditions;
- Impermanent Loss exposure;
- range health and current price position;
- risk classification and supporting evidence;
- validation state and data confidence;
- historical observations and limitations.

The interface must distinguish observed results from predictions and must never
present a historical positive-window share as a future success probability.

## Player decisions

### Fight for Treasure

Continue investigating an opportunity and prepare a deeper analytical plan.
This may open evidence, comparisons, historical windows, and range analysis.

`Fight for Treasure` does not execute a transaction or imply that capital
should be deployed.

### Wait

Place the opportunity on a watch list and monitor whether its conditions,
risks, or supporting evidence change.

### Leave the Treasure

Reject or archive the opportunity because its economics, evidence, or risk are
not suitable for further investigation.

The language should preserve the adventure fantasy while displaying the exact
analytical meaning of every decision.

## Missions

Missions give the user clear objectives and make portfolio monitoring feel like
an expedition.

Example missions:

- investigate a newly discovered liquidity pool;
- review a position approaching its initialized range boundary;
- visit an island after its risk score changes;
- inspect fees available for analytical review;
- reassess capital that has remained idle;
- compare two possible treasure routes;
- complete a historical replay before entering dangerous waters;
- verify conflicting data from two independent sensors;
- review an out-of-range position;
- record a decision in the Captain's Log.

Missions should organize existing analytical capabilities. They must not
introduce transaction execution, capital movement, or unvalidated financial
logic.

## The player's ship

The ship represents the user's journey and current analytical focus.

It may communicate:

- current destination;
- active mission;
- watched opportunity;
- expedition readiness;
- portfolio health;
- recent route and investigation history;
- alerts affecting the planned journey.

The ship may travel visually between locations, but it must never imply that
capital is being moved automatically.

## Product language

Pirate metaphors can add character while a clear financial label remains
available.

| Pirate language | Analytical meaning |
|---|---|
| Treasure Map | Ecosystem dashboard |
| Treasure Chest | Portfolio or stored assets |
| Treasure Spotted | Opportunity detected |
| Expedition | Analytical investigation |
| Fight for Treasure | Continue deeper analysis |
| Wait | Monitor an opportunity |
| Leave the Treasure | Reject or archive an opportunity |
| Captain's Log | Activity and analysis history |
| Safe Harbor | Lower-risk portfolio area |
| Dangerous Waters | Elevated risk conditions |
| Treasure Collected | Observed fee capture |
| Mining Cost | Full-cycle costs |
| Net Treasure | Net analytical result |
| Storm Risk | Volatility or changing risk conditions |
| Range Health | Position relative to its LP range |
| Compass | Navigation, filters, and search |

Metaphors must improve comprehension rather than hide financial meaning.

## Visual direction

### Desired atmosphere

- cinematic pirate exploration;
- mysterious but inviting;
- rich ocean blues, turquoise water, and warm golden light;
- old maps, compass details, ropes, wood, brass, parchment, and stone;
- ships, distant islands, ruins, ports, and hidden caves;
- restrained magical treasure glows;
- environmental motion that makes the world feel alive;
- strong depth, foreground framing, and distant horizons;
- readable modern information panels integrated into the nautical world;
- professional financial information inside an adventurous interface.

### Avoid

- generic corporate dashboards;
- cyberpunk or excessive neon styling;
- casino imagery or gambling language;
- childish cartoon styling;
- excessive visual clutter;
- uniformly dark screens that reduce readability;
- pirate decorations that obscure important data;
- visual states that resemble financial buy or sell signals;
- copied characters, logos, or assets from existing film franchises.

## Dashboard composition

The preferred composition remains:

- captain identity and navigation on the left;
- island/risk summaries across the top;
- a large central living world;
- contextual opportunity or mission details on demand;
- expedition and portfolio summaries along the bottom;
- notifications, settings, and profile access at the top right.

The central world must receive data through props and application state. It
must not contain blockchain queries or financial formulas.

## Motion and sound direction

Potential motion:

- gentle ocean movement;
- ship rocking and sailing routes;
- clouds crossing the horizon;
- birds and distant sails;
- flags reacting to wind;
- tower lights and treasure beacons;
- smoke and volcanic particles;
- treasure chests appearing when opportunities are detected;
- camera travel between islands;
- parchment mission cards unfolding;
- storms forming as risk conditions worsen.

Motion should remain subtle enough for frequent use and must respect reduced
motion preferences.

Sound may be explored later as an optional feature. It should never be required
to understand a notification or analytical state.

## Safety and analytical integrity

Treasure Hunter remains read-only unless a later milestone is separately
authorized and accepted.

It must not:

- request, read, store, or expose private keys or seed phrases;
- sign, submit, or simulate submission of transactions;
- move capital automatically;
- present analytical states as traffic lights, predictions, or entry signals;
- describe historical results as guaranteed future performance;
- hide missing data or failed validation behind a successful visual state;
- allow the adventure layer to overstate analytical confidence.

The adventure layer invites exploration. The analytical layer provides
evidence. Neither layer authorizes capital action.

## Future experience areas

These concepts may guide later design work but do not authorize implementation:

- mission board;
- Captain's Log;
- ship and route customization;
- fog-of-war exploration;
- treasure discovery sequences;
- crew or specialist roles;
- island ports and analytical services;
- expedition history;
- achievements for completing analytical reviews;
- backend-driven world events;
- richer opportunity comparison journeys.

Every future feature remains subject to the project's milestone and safety
gates.

## Reference workflow

New visual references should be grouped by purpose:

1. World map, ocean, and island composition
2. Ships and nautical navigation
3. Mission and treasure-discovery moments
4. Opportunity investigation and decision screens
5. Financial panels, tables, and charts
6. Animation, weather, lighting, and atmosphere
7. Typography, materials, icons, and decorative details

Before a significant design pass, all references in the project reference
folder should be reviewed together. The goal is not literal pixel copying but a
coherent original Treasure Hunter identity grounded in this product vision.
