"""
IPC Database — Mapping key sections of the Indian Penal Code (IPC)
to their legal descriptions, essential ingredients, and elements.
This acts as a local knowledge base to ground prediction, extraction,
and legal reasoning in the FIRE 2026 Competition (Task 1).
"""

IPC_SECTIONS = {
    "Section 34": {
        "title": "Acts done by several persons in furtherance of common intention",
        "description": "When a criminal act is done by several persons in furtherance of the common intention of all, each of such persons is liable for that act in the same manner as if it were done by him alone.",
        "ingredients": [
            "Criminal act done by several persons.",
            "Common intention to commit the criminal act.",
            "Participation of all persons in the commission of the act (active or passive presence/role)."
        ]
    },
    "Section 107": {
        "title": "Abetment of a thing",
        "description": "A person abets the doing of a thing, who instigates any person to do that thing, or engages in conspiracy, or intentionally aids the commission of that act.",
        "ingredients": [
            "Instigating a person to commit an offence.",
            "Engaging in a conspiracy to commit an offence, followed by an act.",
            "Intentionally aiding (by act or illegal omission) the commission of an offence."
        ]
    },
    "Section 109": {
        "title": "Punishment of abetment if the act abetted is committed in consequence",
        "description": "Whoever abets any offence shall, if the act abetted is committed in consequence of the abetment, and no express provision is made by this Code for the punishment of such abetment, be punished with the punishment provided for the offence.",
        "ingredients": [
            "Abetment of an offence.",
            "Act abetted is committed in consequence of the abetment.",
            "No express provision exists in the Code for punishing such abetment."
        ]
    },
    "Section 120A": {
        "title": "Definition of criminal conspiracy",
        "description": "When two or more persons agree to do, or cause to be done, an illegal act, or an act which is not illegal by illegal means, such an agreement is designated a criminal conspiracy.",
        "ingredients": [
            "Agreement between two or more persons.",
            "Agreement is to commit an illegal act, or a legal act by illegal means.",
            "Overt act done in pursuance of the agreement (except where the agreement is to commit an offence)."
        ]
    },
    "Section 120B": {
        "title": "Punishment of criminal conspiracy",
        "description": "Whoever is a party to a criminal conspiracy to commit an offence punishable with death, imprisonment for life or rigorous imprisonment for a term of two years or upwards, shall be punished in the same manner as if he had abetted such offence.",
        "ingredients": [
            "Being a party to a criminal conspiracy.",
            "Conspiracy to commit an offence punishable with death, life imprisonment, or rigorous imprisonment >= 2 years."
        ]
    },
    "Section 141": {
        "title": "Unlawful assembly",
        "description": "An assembly of five or more persons is designated an unlawful assembly, if the common object of the persons composing that assembly is to overawe by criminal force, or to resist execution of law, or to commit mischief or criminal trespass, etc.",
        "ingredients": [
            "Assembly of five or more persons.",
            "Common object to overawe the government, resist execution of law, commit mischief/trespass, or use criminal force to compel any person to do what he is not legally bound to do."
        ]
    },
    "Section 143": {
        "title": "Punishment for being member of unlawful assembly",
        "description": "Whoever is a member of an unlawful assembly, shall be punished with imprisonment of either description for a term which may extend to six months, or with fine, or with both.",
        "ingredients": [
            "Being a member of an unlawful assembly (as defined in Section 141).",
            "Knowing of the facts which render the assembly unlawful."
        ]
    },
    "Section 147": {
        "title": "Punishment for rioting",
        "description": "Whoever is guilty of rioting, shall be punished with imprisonment of either description for a term which may extend to two years, or with fine, or with both.",
        "ingredients": [
            "Being member of an unlawful assembly.",
            "Force or violence used by the unlawful assembly, or by any member thereof, in prosecution of the common object."
        ]
    },
    "Section 148": {
        "title": "Rioting, armed with deadly weapon",
        "description": "Whoever is guilty of rioting, being armed with a deadly weapon or anything which, used as a weapon of offence, is likely to cause death, shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        "ingredients": [
            "Committing the offence of rioting under Section 147.",
            "Being armed with a deadly weapon or anything likely to cause death."
        ]
    },
    "Section 149": {
        "title": "Every member of unlawful assembly guilty of offence committed in prosecution of common object",
        "description": "If an offence is committed by any member of an unlawful assembly in prosecution of the common object of that assembly, or such as the members of that assembly knew to be likely to be committed in prosecution of that object, every person who, at the time of the committing of that offence, is a member of the same assembly, is guilty of that offence.",
        "ingredients": [
            "Commission of an offence by a member of an unlawful assembly.",
            "Offence committed in prosecution of the common object of the assembly, or was known to be likely to be committed.",
            "Accused was a member of the assembly at the time of commission."
        ]
    },
    "Section 299": {
        "title": "Culpable homicide",
        "description": "Whoever causes death by doing an act with the intention of causing death, or with the intention of causing such bodily injury as is likely to cause death, or with the knowledge that he is likely by such act to cause death, commits the offence of culpable homicide.",
        "ingredients": [
            "Causing death of a human being.",
            "Act done with intention of causing death, OR",
            "Act done with intention of causing bodily injury likely to cause death, OR",
            "Act done with knowledge that the act is likely to cause death."
        ]
    },
    "Section 300": {
        "title": "Murder",
        "description": "Except in the cases hereinafter excepted, culpable homicide is murder, if the act by which the death is caused is done with the intention of causing death, or causing bodily injury sufficient in the ordinary course of nature to cause death, or if it is imminently dangerous.",
        "ingredients": [
            "Intention of causing death, OR",
            "Intention of causing bodily injury sufficient in the ordinary course of nature to cause death, OR",
            "Knowledge that the act is so imminently dangerous that it must in all probability cause death.",
            "Does not fall under the five Exceptions (Grave and Sudden Provocation, Private Defence, Public Servant acting in good faith, Sudden Fight, Consent)."
        ]
    },
    "Section 302": {
        "title": "Punishment for murder",
        "description": "Whoever commits murder shall be punished with death, or imprisonment for life, and shall also be liable to fine.",
        "ingredients": [
            "Accused committed murder as defined in Section 300."
        ]
    },
    "Section 304": {
        "title": "Punishment for culpable homicide not amounting to murder",
        "description": "Punishes culpable homicide not amounting to murder (Part I: act done with intention of causing death or bodily injury likely to cause death; Part II: act done with knowledge but without intention).",
        "ingredients": [
            "Culpable Homicide committed falling under the Exceptions to Section 300.",
            "Part I: Intent to cause death or injury likely to cause death (imprisonment up to life or 10 years).",
            "Part II: Knowledge that the act is likely to cause death, but without intent (imprisonment up to 10 years)."
        ]
    },
    "Section 304B": {
        "title": "Dowry death",
        "description": "Where the death of a woman is caused by any burns or bodily injury or occurs otherwise than under normal circumstances within seven years of her marriage and it is shown that soon before her death she was subjected to cruelty or harassment by her husband or any relative of her husband for, or in connection with, any demand for dowry, such death shall be called 'dowry death'.",
        "ingredients": [
            "Death of a woman caused by burns, bodily injury, or abnormal circumstances.",
            "Death occurs within seven years of her marriage.",
            "Woman was subjected to cruelty or harassment by her husband or his relatives soon before her death.",
            "Cruelty or harassment was for, or in connection with, a demand for dowry."
        ]
    },
    "Section 306": {
        "title": "Abetment of suicide",
        "description": "If any person commits suicide, whoever abets the commission of such suicide, shall be punished with imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine.",
        "ingredients": [
            "Commission of suicide by a person.",
            "Abetment of the suicide by the accused (instigation, conspiracy, or aid)."
        ]
    },
    "Section 307": {
        "title": "Attempt to murder",
        "description": "Whoever does any act with such intention or knowledge, and under such circumstances that, if he by that act caused death, he would be guilty of murder, shall be punished with imprisonment of either description for a term which may extend to ten years, and shall also be liable to fine.",
        "ingredients": [
            "Doing of an act.",
            "Act done with intention or knowledge that if it succeeded, it would amount to murder.",
            "Act fell short of causing death."
        ]
    },
    "Section 308": {
        "title": "Attempt to commit culpable homicide",
        "description": "Whoever does any act with such intention or knowledge and under such circumstances that, if he by that act caused death, he would be guilty of culpable homicide not amounting to murder, shall be punished with imprisonment up to 3 years or fine, or both.",
        "ingredients": [
            "Doing of an act.",
            "Act done with intention or knowledge that if it caused death, it would be culpable homicide not amounting to murder.",
            "Act fell short of causing death."
        ]
    },
    "Section 319": {
        "title": "Hurt",
        "description": "Whoever causes bodily pain, disease or infirmity to any person is said to cause hurt.",
        "ingredients": [
            "Causing of bodily pain, disease, or infirmity to another person."
        ]
    },
    "Section 320": {
        "title": "Grievous hurt",
        "description": "Only the following kinds of hurt are designated as 'grievous': Emasculation, Permanent privation of the sight of either eye, Permanent privation of the hearing of either ear, Privation of any member or joint, Destruction or permanent impairing of the powers of any member or joint, Permanent disfiguration of the head or face, Fracture or dislocation of a bone or tooth, Any hurt which endangers life or which causes the sufferer to be in severe bodily pain, or unable to follow his ordinary pursuits for 20 days.",
        "ingredients": [
            "Hurt caused falls into one of the 8 designated categories.",
            "Fracture, dislocation of bone/tooth, or endangering life are the most common."
        ]
    },
    "Section 323": {
        "title": "Punishment for voluntarily causing hurt",
        "description": "Whoever, except in the case provided for by section 334, voluntarily causes hurt, shall be punished with imprisonment of either description for a term which may extend to one year, or with fine which may extend to one thousand rupees, or with both.",
        "ingredients": [
            "Voluntarily causing hurt as defined in Section 319.",
            "Not falling under grave and sudden provocation."
        ]
    },
    "Section 324": {
        "title": "Voluntarily causing hurt by dangerous weapons or means",
        "description": "Whoever, except in the case provided for by section 334, voluntarily causes hurt by means of any instrument for shooting, stabbing or cutting, or any instrument which, used as a weapon of offence, is likely to cause death, or by means of fire or any heated substance, etc., shall be punished with imprisonment up to 3 years.",
        "ingredients": [
            "Voluntarily causing hurt under Section 319.",
            "Using a dangerous weapon, instrument for cutting/stabbing, fire, poison, corrosive substance, or explosive."
        ]
    },
    "Section 325": {
        "title": "Punishment for voluntarily causing grievous hurt",
        "description": "Whoever, except in the case provided for by section 335, voluntarily causes grievous hurt, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.",
        "ingredients": [
            "Voluntarily causing hurt.",
            "The hurt caused is 'grievous hurt' as defined in Section 320."
        ]
    },
    "Section 326": {
        "title": "Voluntarily causing grievous hurt by dangerous weapons or means",
        "description": "Whoever, except in the case provided for by section 335, voluntarily causes grievous hurt by means of any instrument for shooting, stabbing or cutting, or any instrument which, used as a weapon of offence, is likely to cause death, or by means of fire or any heated substance, etc., shall be punished with imprisonment for life, or with imprisonment of either description for a term which may extend to ten years.",
        "ingredients": [
            "Voluntarily causing grievous hurt under Section 320/325.",
            "Using a dangerous weapon or instrument for cutting/stabbing/shooting, fire, poison, etc."
        ]
    },
    "Section 326A": {
        "title": "Voluntarily causing grievous hurt by use of acid, etc.",
        "description": "Whoever causes permanent or partial damage or deformity to, or burns or maims or disfigures or disables, any part or parts of the body of a person or causes grievous hurt by throwing acid on or by administering acid to that person, shall be punished with imprisonment not less than 10 years up to life.",
        "ingredients": [
            "Throwing acid on or administering acid to a person.",
            "Intention or knowledge of causing permanent/partial damage, deformity, burns, disfigurement, or disability."
        ]
    },
    "Section 339": {
        "title": "Wrongful restraint",
        "description": "Whoever voluntarily obstructs any person so as to prevent that person from proceeding in any direction in which that person has a right to proceed, is said wrongfully to restrain that person.",
        "ingredients": [
            "Obstruction of a person voluntarily.",
            "Prevention of that person from proceeding in a direction in which they have a right to proceed."
        ]
    },
    "Section 340": {
        "title": "Wrongful confinement",
        "description": "Whoever wrongfully restrains any person in such a manner as to prevent that person from proceeding beyond certain circumscribing limits, is said wrongfully to confine that person.",
        "ingredients": [
            "Wrongful restraint of a person (Section 339).",
            "Restraint is such that they are prevented from proceeding beyond certain circumscribing limits."
        ]
    },
    "Section 341": {
        "title": "Punishment for wrongful restraint",
        "description": "Whoever wrongfully restrains any person shall be punished with simple imprisonment for a term which may extend to one month, or with fine which may extend to five hundred rupees, or with both.",
        "ingredients": [
            "Committing the offence of wrongful restraint under Section 339."
        ]
    },
    "Section 342": {
        "title": "Punishment for wrongful confinement",
        "description": "Whoever wrongfully confines any person shall be punished with imprisonment of either description for a term which may extend to one year, or with fine which may extend to one thousand rupees, or with both.",
        "ingredients": [
            "Committing the offence of wrongful confinement under Section 340."
        ]
    },
    "Section 354": {
        "title": "Assault or criminal force to woman with intent to outrage her modesty",
        "description": "Whoever assaults or uses criminal force to any woman, intending to outrage or knowing it to be likely that he will thereby outrage her modesty, shall be punished with imprisonment not less than one year up to five years, and fine.",
        "ingredients": [
            "Assault or use of criminal force to a woman.",
            "Intention or knowledge that modesty of the woman will be outraged."
        ]
    },
    "Section 354A": {
        "title": "Sexual harassment and punishment for sexual harassment",
        "description": "A man committing physical contact, demand/request for sexual favors, showing pornography against her will, or making sexually coloured remarks, is guilty of sexual harassment.",
        "ingredients": [
            "Physical contact and advances involving unwelcome sexual overtures; OR",
            "Demand or request for sexual favours; OR",
            "Showing pornography against a woman's will; OR",
            "Making sexually coloured remarks."
        ]
    },
    "Section 361": {
        "title": "Kidnapping from lawful guardianship",
        "description": "Whoever takes or entices any minor under sixteen years of age if a male, or under eighteen years of age if a female, or any person of unsound mind, out of the keeping of the lawful guardian without consent of such guardian, is said to kidnap from lawful guardianship.",
        "ingredients": [
            "Taking or enticing away of a minor (<16 for male, <18 for female) or unsound person.",
            "Taking is out of lawful guardianship.",
            "Without the consent of the lawful guardian."
        ]
    },
    "Section 362": {
        "title": "Abduction",
        "description": "Whoever by force compels, or by any deceitful means induces, any person to go from any place, is said to abduct that person.",
        "ingredients": [
            "Compelling by force OR inducing by deceitful means.",
            "Moving the person from one place to another."
        ]
    },
    "Section 363": {
        "title": "Punishment for kidnapping",
        "description": "Whoever kidnaps any person from India or from lawful guardianship, shall be punished with imprisonment of either description for a term which may extend to seven years, and shall also be liable to fine.",
        "ingredients": [
            "Committing kidnapping from India or lawful guardianship (Section 359/361)."
        ]
    },
    "Section 364A": {
        "title": "Kidnapping for ransom, etc.",
        "description": "Whoever kidnaps or abducts any person and keeps them in confinement, threatening to cause death or hurt, or by their conduct gives rise to reasonable apprehension, to compel government or person to pay ransom or do/abstain from doing any act.",
        "ingredients": [
            "Kidnapping or abducting any person.",
            "Keeping them in detention/confinement.",
            "Threatening to cause death or hurt, or causing reasonable apprehension of death/hurt.",
            "Purpose is to compel government, foreign state, or person to pay ransom or do/abstain from any act."
        ]
    },
    "Section 375": {
        "title": "Rape",
        "description": "A man is said to commit 'rape' if he penetrates, inserts any object/part, manipulates, or applies mouth to vagina, urethra, anus, or mouth of a woman under 7 circumstances (against her will, without consent, consent obtained by fear of death/hurt, consent under false belief, consent when she is intoxicated/unsound, when she is under 18 years, or unable to communicate consent).",
        "ingredients": [
            "Sexual acts (penetration, insertion, manipulation, oral sex) committed by a man on a woman.",
            "Occurs under any of the seven enumerated circumstances (e.g. without consent, minor < 18)."
        ]
    },
    "Section 376": {
        "title": "Punishment for rape",
        "description": "Punishment for rape: basic sentence of rigorous imprisonment not less than 10 years up to life, and fine. Enhanced punishments apply for gang rape (376D) or custodial rape.",
        "ingredients": [
            "Accused committed rape as defined under Section 375."
        ]
    },
    "Section 378": {
        "title": "Theft",
        "description": "Whoever, intending to take dishonestly any moveable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft.",
        "ingredients": [
            "Dishonest intention to take property.",
            "Property must be moveable.",
            "Taken out of the possession of another person.",
            "Without that person's consent.",
            "Moving the property in order to such taking."
        ]
    },
    "Section 379": {
        "title": "Punishment for theft",
        "description": "Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        "ingredients": [
            "Accused committed theft as defined in Section 378."
        ]
    },
    "Section 383": {
        "title": "Extortion",
        "description": "Whoever intentionally puts any person in fear of any injury to that person, or to any other, and thereby dishonestly induces the person so put in fear to deliver to any person any property or valuable security, commits extortion.",
        "ingredients": [
            "Intentionally putting a person in fear of injury.",
            "Dishonest inducement of that person to deliver property or valuable security."
        ]
    },
    "Section 384": {
        "title": "Punishment for extortion",
        "description": "Whoever commits extortion shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        "ingredients": [
            "Accused committed extortion as defined in Section 383."
        ]
    },
    "Section 390": {
        "title": "Robbery",
        "description": "In all robbery there is either theft or extortion. Theft is robbery if, in order to the committing or carrying away of the property, the offender voluntarily causes or attempts to cause death, hurt, or wrongful restraint.",
        "ingredients": [
            "Offence is either theft or extortion.",
            "For theft: offender causes or attempts to cause death, hurt, or wrongful restraint or fear of instant death/hurt/restraint to commit or carry away property.",
            "For extortion: offender at the time of committing is in presence of the person put in fear, and commits extortion by putting that person in fear of instant death/hurt/restraint."
        ]
    },
    "Section 391": {
        "title": "Dacoity",
        "description": "When five or more persons conjointly commit or attempt to commit a robbery, or where the whole number of persons conjointly committing or attempting to commit a robbery, and persons present and aiding, amount to five or more, every person so committing, attempting or aiding, is said to commit dacoity.",
        "ingredients": [
            "Conjoint commission or attempt of robbery.",
            "Number of persons involved (acting together, committing, attempting, or aiding) must be five or more."
        ]
    },
    "Section 392": {
        "title": "Punishment for robbery",
        "description": "Whoever commits robbery shall be punished with rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine (extended to 14 years if committed on highway between sunset and sunrise).",
        "ingredients": [
            "Accused committed robbery as defined in Section 390."
        ]
    },
    "Section 395": {
        "title": "Punishment for dacoity",
        "description": "Whoever commits dacoity shall be punished with imprisonment for life, or with rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine.",
        "ingredients": [
            "Accused committed dacoity as defined in Section 391."
        ]
    },
    "Section 396": {
        "title": "Dacoity with murder",
        "description": "If any one of five or more persons, who are conjointly committing dacoity, commits murder in so committing dacoity, every one of those persons shall be punished with death, or imprisonment for life, or rigorous imprisonment for a term which may extend to ten years, and shall also be liable to fine.",
        "ingredients": [
            "Commission of dacoity by five or more persons.",
            "Murder committed by one of the members in the course of the dacoity.",
            "All members are liable for the murder."
        ]
    },
    "Section 405": {
        "title": "Criminal breach of trust",
        "description": "Whoever, being in any manner entrusted with property, or with any dominion over property, dishonestly misappropriates or converts to his own use that property, or dishonestly uses or disposes of that property in violation of any direction of law.",
        "ingredients": [
            "Entrustment of property or dominion over property to the accused.",
            "Dishonest misappropriation, conversion, use, or disposal of that property in violation of law or contract."
        ]
    },
    "Section 406": {
        "title": "Punishment for criminal breach of trust",
        "description": "Whoever commits criminal breach of trust shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        "ingredients": [
            "Accused committed criminal breach of trust as defined in Section 405."
        ]
    },
    "Section 409": {
        "title": "Criminal breach of trust by public servant, or by banker, merchant or agent",
        "description": "Whoever, being entrusted with property as a public servant or agent, commits criminal breach of trust, shall be punished with imprisonment for life, or up to 10 years and fine.",
        "ingredients": [
            "Entrustment of property to the accused in their capacity as a public servant, banker, merchant, factor, broker, attorney, or agent.",
            "Committing criminal breach of trust in respect of that property."
        ]
    },
    "Section 411": {
        "title": "Dishonestly receiving stolen property",
        "description": "Whoever dishonestly receives or retains any stolen property, knowing or having reason to believe the same to be stolen property, shall be punished with imprisonment up to 3 years or fine, or both.",
        "ingredients": [
            "Property is stolen property.",
            "Accused received or retained it.",
            "Accused did so dishonestly, knowing or having reason to believe it was stolen."
        ]
    },
    "Section 415": {
        "title": "Cheating",
        "description": "Whoever, by deceiving any person, fraudulently or dishonestly induces the person so deceived to deliver any property to any person, or to consent that any person shall retain any property, or intentionally induces the person so deceived to do or omit to do anything.",
        "ingredients": [
            "Deception of any person.",
            "Fraudulent or dishonest inducement to deliver property or consent to retain property, OR",
            "Intentional inducement to do or omit to do something which causes or is likely to cause damage or harm in body, mind, reputation, or property."
        ]
    },
    "Section 420": {
        "title": "Cheating and dishonestly inducing delivery of property",
        "description": "Whoever cheats and thereby dishonestly induces the person deceived to deliver any property to any person, or to make, alter or destroy the whole or any part of a valuable security, shall be punished with imprisonment up to 7 years.",
        "ingredients": [
            "Committing cheating as defined in Section 415.",
            "Inducing delivery of property or valuable security, or altering/destroying a valuable security."
        ]
    },
    "Section 425": {
        "title": "Mischief",
        "description": "Whoever with intent to cause, or knowing that he is likely to cause, wrongful loss or damage to the public or to any person, causes the destruction of any property, or any such change in any property or in the situation thereof as destroys or diminishes its value.",
        "ingredients": [
            "Intention or knowledge to cause wrongful loss or damage.",
            "Destruction of property OR change in property/situation that destroys/diminishes its value or utility."
        ]
    },
    "Section 441": {
        "title": "Criminal trespass",
        "description": "Whoever enters into or upon property in the possession of another with intent to commit an offence or to intimidate, insult or annoy any person in possession of such property, or having lawfully entered, unlawfully remains.",
        "ingredients": [
            "Entry into or upon property in possession of another, OR unlawfully remaining after lawful entry.",
            "Intent to commit an offence, OR to intimidate, insult, or annoy the person in possession."
        ]
    },
    "Section 447": {
        "title": "Punishment for criminal trespass",
        "description": "Whoever commits criminal trespass shall be punished with imprisonment of either description for a term which may extend to three months, or with fine which may extend to five hundred rupees, or with both.",
        "ingredients": [
            "Accused committed criminal trespass as defined in Section 441."
        ]
    },
    "Section 448": {
        "title": "Punishment for house-trespass",
        "description": "Whoever commits house-trespass shall be punished with imprisonment of either description for a term which may extend to one year, or with fine which may extend to one thousand rupees, or with both.",
        "ingredients": [
            "Committing house-trespass (criminal trespass by entering/remaining in any building, tent, or vessel used as human dwelling/worship)."
        ]
    },
    "Section 452": {
        "title": "House-trespass after preparation for hurt, assault or wrongful restraint",
        "description": "Whoever commits house-trespass, having made preparation for causing hurt to any person or for assaulting any person, or for wrongfully restraining any person, shall be punished with imprisonment up to 7 years.",
        "ingredients": [
            "Committing house-trespass.",
            "Having made preparation before entry for causing hurt, assault, or wrongful restraint to any person."
        ]
    },
    "Section 498A": {
        "title": "Husband or relative of husband of a woman subjecting her to cruelty",
        "description": "Whoever, being the husband or the relative of the husband of a woman, subjects such woman to cruelty shall be punished with imprisonment for a term which may extend to three years and shall also be liable to fine.",
        "ingredients": [
            "Woman is married.",
            "Accused is her husband or relative of her husband.",
            "Woman was subjected to cruelty (wilful conduct likely to drive her to suicide/grave injury, or harassment to coerce her/relatives to meet unlawful dowry demands)."
        ]
    },
    "Section 503": {
        "title": "Criminal intimidation",
        "description": "Whoever threatens another with any injury to his person, reputation or property, or to the person or reputation of any one in whom that person is interested, with intent to cause alarm to that person, or to cause that person to do any act which he is not legally bound to do.",
        "ingredients": [
            "Threatening a person with injury to person, reputation, or property.",
            "Intent to cause alarm, OR force them to do what they are not bound to do, or omit what they are entitled to do."
        ]
    },
    "Section 506": {
        "title": "Punishment for criminal intimidation",
        "description": "Whoever commits the offence of criminal intimidation shall be punished with imprisonment up to 2 years, or fine, or both (up to 7 years if threat is to cause death or grievous hurt).",
        "ingredients": [
            "Accused committed criminal intimidation under Section 503.",
            "Enhanced penalty if the threat is to cause death, grievous hurt, destruction of property by fire, or to impute unchastity to a woman."
        ]
    },
    "Section 511": {
        "title": "Punishment for attempting to commit offences punishable with imprisonment for life or other imprisonment",
        "description": "Whoever attempts to commit an offence punishable by this Code with imprisonment for life or imprisonment, or to cause such an offence to be committed, and in such attempt does any act towards the commission of the offence, shall, where no express provision is made by this Code, be punished with half of the longest term of imprisonment provided.",
        "ingredients": [
            "Intent to commit an offence punishable under IPC.",
            "Act done towards the commission of the offence (beyond mere preparation).",
            "Offence fell short of completion."
        ]
    }
}

# -------------------------------------------------------------
# Dynamic enrichment of IPC_SECTIONS with keywords, related, aliases
# -------------------------------------------------------------
import re

def enrich_ipc_sections():
    # 1. Define groups of closely related sections
    groups = [
        {"Section 299", "Section 300", "Section 302", "Section 304", "Section 304B", "Section 307", "Section 308", "Section 309"},
        {"Section 319", "Section 320", "Section 323", "Section 324", "Section 325", "Section 326", "Section 326A", "Section 326B"},
        {"Section 34", "Section 120A", "Section 120B", "Section 107", "Section 109", "Section 141", "Section 143", "Section 147", "Section 148", "Section 149"},
        {"Section 359", "Section 360", "Section 361", "Section 362", "Section 363", "Section 364", "Section 365", "Section 366"},
        {"Section 375", "Section 376", "Section 376D", "Section 354", "Section 354A", "Section 354B", "Section 354C", "Section 354D", "Section 509"},
        {"Section 378", "Section 379", "Section 380", "Section 383", "Section 384", "Section 390", "Section 391", "Section 392", "Section 395", "Section 396", "Section 397", "Section 411"},
        {"Section 403", "Section 405", "Section 406", "Section 409", "Section 420"},
        {"Section 441", "Section 447", "Section 448", "Section 452"},
        {"Section 463", "Section 464", "Section 465", "Section 467", "Section 468", "Section 471"},
        {"Section 498A", "Section 304B", "Section 406"}
    ]

    stop_words = {
        "and", "the", "for", "with", "that", "this", "from", "shall", "under",
        "which", "another", "other", "their", "there", "these", "those", "being",
        "having", "doing", "causes", "causing", "caused", "person", "persons",
        "commits", "committed", "punished", "punishment", "imprisonment", "fine",
        "offence", "offences", "either", "description", "extend", "years", "months",
        "section", "code", "whoever", "means", "said", "liable", "thereof", "therein",
        "provided", "committing", "commit", "thereby", "thereafter", "any", "all",
        "who", "whom", "whose", "does", "done", "doing", "gets", "got", "has", "have"
    }

    legal_phrases_to_match = [
        "common intention", "grievous hurt", "criminal conspiracy", "wrongful restraint",
        "criminal intimidation", "dowry death", "attempt to murder", "criminal breach of trust",
        "unlawful assembly", "culpable homicide", "death by negligence", "kidnapping for ransom",
        "criminal force", "criminal trespass", "house trespass", "valuable security", "forged document",
        "dishonest misappropriation"
    ]

    for key, data in IPC_SECTIONS.items():
        # A. Generate aliases
        match = re.search(r"Section\s+([0-9]+[A-Z]*)", key)
        if match:
            num = match.group(1)
            data["aliases"] = [
                num,
                f"IPC {num}",
                f"Sec {num}",
                f"Section {num}"
            ]
        else:
            data["aliases"] = [key]

        # B. Generate keywords and phrases from title, description, and ingredients
        combined_text = " ".join([
            data.get("title", ""),
            data.get("description", ""),
            " ".join(data.get("ingredients", []))
        ]).lower()

        found_phrases = []
        for phrase in legal_phrases_to_match:
            if phrase in combined_text:
                found_phrases.append(phrase)

        words = re.findall(r"\b[a-z]{3,}\b", combined_text)
        unique_kws = list(found_phrases)
        for w in words:
            if w not in stop_words and w not in unique_kws:
                is_sub = False
                for phrase in found_phrases:
                    if w in phrase:
                        is_sub = True
                        break
                if not is_sub:
                    unique_kws.append(w)
        data["keywords"] = unique_kws[:25]

        # C. Generate related sections
        related_set = set()
        for ref_key in IPC_SECTIONS.keys():
            if ref_key == key:
                continue
            ref_num = ref_key.split()[-1]
            if re.search(r"\b" + re.escape(ref_num) + r"\b", data.get("description", "")) or \
               re.search(r"\b" + re.escape(ref_num) + r"\b", data.get("title", "")):
                related_set.add(ref_key)
                
        for gp in groups:
            if key in gp:
                related_set.update(gp)
        
        related_set.discard(key)
        data["related"] = sorted(list(related_set))

enrich_ipc_sections()
