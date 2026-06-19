# Report Outline

1. GitHub repository link
   - Placeholder: add repository URL here
2. Live demo URL
   - Placeholder: add deployed dashboard URL here if available
3. Executive summary
   - ShopRadar helps future small-business owners estimate whether a district is already too crowded.
4. Target customer
   - First-time founders of beverage shops, cafes, restaurants, salons, and niche retail stores in Taiwan.
5. Evidence of demand and data acquisition process
   - Manual site-selection research is slow and fragmented.
   - Official open data provides enough raw signals for a lightweight MVP.
6. Willingness to pay
   - Customers may pay for a one-time location report before signing a lease.
7. Technical architecture
   - Open data ingestion, cleaning, SQLite storage, heuristic competition scoring, Streamlit delivery.
8. Data sources
   - Official Taiwan business/tax registry
   - Offline sample fallback for demo reliability
9. Storage and processing
   - Raw CSV/ZIP, cleaned CSV, SQLite database
10. Delivery interface
    - Local Streamlit dashboard
11. Business model
    - Free search, paid district report, subscription monitoring
12. Go-to-market difficulties
    - Need user trust, better data coverage, and clearer pricing
13. Scalability and cost
    - Cheap MVP on local files, future move to scheduled ingestion and warehouse storage
14. Limitations and future work
    - Sample size, heuristic scoring, coarse address parsing, need for richer data
