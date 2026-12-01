# AR60 battlecard: November 2026

For sales reps selling the Acme Sensing AR60. Competitor claims cite the quote IDs in `messaging/`, and our
claims cite `config/our_messaging.json`. Every quote was verified against this month's snapshot.

## What changed this month

- **Kestrel moved onto our turf.** Its headline changed from range to "Privacy-first occupancy sensing with radar" [KES-07], and it added people counting [KES-09]. Expect Kestrel in every privacy-led office deal now.
- **Kestrel cut its cloud price** to €3 per sensor per month [KES-11].
- **Brightfield added a wired Modbus version** [BRI-06]. It can now appear in building automation tenders, not only retrofit projects.
- **Nordvik expanded from retail into offices** [NOR-06], still with camera-based counting.

## Kestrel Sensing: Kestrel Radar 60

**Their pitch:** privacy-first radar that counts people and covers more floor per sensor [KES-07, KES-02].

**Where they win**
- Range: they claim up to 10 m [KES-02]; our presence range is up to 8 m for a moving person [ACME-06].
- US projects: they claim CE and FCC certification [KES-04]. Our FCC certification is pending, expected Q2 2027 [ACME-07].
- BACnet/IP without a gateway [KES-03]. We support Modbus RTU [ACME-05].

**Where we win**
- People who sit still. We detect a seated person from breathing alone, up to 5 m away [ACME-01]. Kestrel's page makes no claim about stationary detection.
- Counting capacity. We count up to 8 people in a 6 × 6 m zone [ACME-03]; their new firmware counts up to 6 per zone [KES-09].
- No subscription required. Their analytics run in their cloud [KES-05]; our sensor outputs data over Modbus to the customer's own system [ACME-05].

**Questions to ask the prospect**
- "How will you handle people who sit still for 20 minutes or more, like in focus rooms?"
- "Do you want occupancy data in your own BMS, or in a vendor cloud with a monthly fee per sensor?"

**Landmines to avoid**
- Don't claim FCC certification for US deals. Qualify on timing instead [ACME-07].
- Don't compete on range alone.

## Brightfield Labs: Sentra P2

**Their pitch:** cheap, battery-powered, installs in minutes [BRI-01, BRI-02].

**Where they win**
- Price: from €39 per sensor [BRI-05].
- Installation: battery life up to 5 years over LoRaWAN, no electrician [BRI-03].

**Where we win**
- Counting. Sentra P2's page claims presence only; we count up to 8 people [ACME-03].
- Stationary detection. Their radar only wakes when the PIR sees motion [BRI-04]. A person who sits still may not trigger the PIR at all, so ask how they handle it.
- Accuracy you can quote: 95 % counting accuracy with up to 5 people, in internal tests [ACME-04].

**Questions to ask the prospect**
- "Do you need to know how many people are in the room, or only whether it's occupied?"
- "Who replaces batteries across hundreds of sensors, and how often?"

**Landmines to avoid**
- Don't fight on hardware price. Sell room-level data quality instead.

## Nordvik Vision: Nordvik Count

**Their pitch:** the most accurate people counter, with edge AI vision [NOR-01, NOR-02].

**Where they win**
- Accuracy headline: they claim 98% accuracy [NOR-02]. Ours is 95 % with up to 5 people, in internal tests [ACME-04].
- Retail analytics: footfall, conversion, and queue length [NOR-05].

**Where we win**
- No camera at all. Nordvik processes images on the device and deletes them [NOR-04]; the AR60 never creates images [ACME-02]. In offices, hotel rooms, and washrooms, "no camera" is easier to approve than "camera with deletion".
- Offices are our core use case [ACME-08]; Nordvik only added workplace occupancy this month [NOR-06].

**Questions to ask the prospect**
- "Will your works council or employees accept a camera in meeting rooms, even an anonymized one?"
- "Under what conditions was the 98% measured?"

**Landmines to avoid**
- Don't claim higher accuracy than Nordvik. Win on privacy and approval speed.
