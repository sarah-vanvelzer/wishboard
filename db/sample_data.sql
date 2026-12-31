-- Made-up themes and gifts for trying the app without a Pinterest export.
-- Load into a separate, empty database (see README), never your real one.

INSERT INTO themes (id, cluster, name, giftability, reason, size, score) VALUES
    (1, 0, 'Trail Running', 9, 'Running gear is easy to buy and wrap.', 36, 54),
    (2, 1, 'Cozy Reading Nook', 8, 'Books, lamps, and blankets all make good gifts.', 25, 40),
    (3, 2, 'Home Baking', 8, 'There are plenty of useful baking tools to choose from.', 16, 32);

INSERT INTO gifts (theme_id, name, why, link, source) VALUES
    (1, 'Sample Running Vest', 'Carries water and snacks on long trail runs.', 'https://example.com/running-vest', 'Sample data'),
    (1, 'Sample Trail Socks', 'Cushioned socks for rocky paths.', 'https://example.com/trail-socks', 'Sample data'),
    (2, 'Sample Reading Lamp', 'Warm light for reading at night.', 'https://example.com/reading-lamp', 'Sample data'),
    (2, 'Sample Knit Blanket', 'A soft layer for a favourite chair.', 'https://example.com/knit-blanket', 'Sample data'),
    (3, 'Sample Dutch Oven', 'Great for crusty homemade bread.', 'https://example.com/dutch-oven', 'Sample data'),
    (3, 'Sample Baking Scale', 'Makes recipes more consistent.', 'https://example.com/baking-scale', 'Sample data');