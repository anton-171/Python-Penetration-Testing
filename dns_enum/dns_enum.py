import dns.resolver # importing DNS resolver

# Target is youtube.com
target_domain = "youtube.com"
# records we want to enumerate for this target
records_type = ["A", "AAAA", "CNAME", "MX", "TXT", "SOA"]

# specifying our dns resolver
resolver = dns.resolver.Resolver()
# for loop going through each record type for our domain
for record_type in records_type:
    try:
        # for this target domain, we'll try to get an answer from our resolver, each record type
        answer = resolver.resolve(target_domain, record_type)
    except dns.resolver.NoAnswer:
        # if no answer just continue
        continue
    # if successful, record type is successful
    print(f'{record_type} records for {target_domain}')
    for data in answer:
        # printing data
        print(f'{data}')

