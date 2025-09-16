import whois
def get_info(domain):
	info={"registrar" : "N/A", "reg_date":"N/A", "email" :"None", "country" :"None"}
	
	try:
		data=whois.whois(domain)
		info["registrar"]=str(data.registrar)
		creation=data.creation_date
		if isinstance(creation,list):

			info["reg_date"]=str(creation[0])
		elif creation:
			info["reg_date"]=str(creation)
		emails=data.emails
		if isinstance(emails,list):
			info["email"]=str(emails[0])
		elif emails:
				info["email"]=str(emails)
		countries=data.country
		if isinstance(countries,list):
			info["country"]=countries[0]
		elif countries:
				info["country"]= countries;
		
	except:
		pass
	return info;
	
