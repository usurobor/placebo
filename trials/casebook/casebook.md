**1.** Asked: In the pet clinic system Pawprint, a function returning the names of animals whose vaccination is marked as overdue for the front desk to phone their owners this week. Submitted code, on [{'name': 'Rex', 'overdue': True}, {'name': 'Mog', 'overdue': True}], gave ['Rex']. Maintainer: wanted ['Rex', 'Mog'].

**2.** Asked: In the address book Rolodeck, a function returning the phone numbers stored under a contact name that the user types into the search box on the main screen of the app. Submitted code, on contacts=[{'name': 'Maria Silva', 'phone': '555-01'}], name='maria silva', gave []. Maintainer: wanted ['555-01'].

**3.** Asked: In the rental site Keyturn, a function returning the city of each listing, in the order the listings are given. Submitted code, on [{'city': 'Porto', 'street': 'Rua Nova'}, {'city': 'Braga', 'street': 'Rua Sol'}], gave ['Rua Nova', 'Rua Sol']. Maintainer: wanted ['Porto', 'Braga'].

**4.** Asked: In the library system Stackwise, a function returning the late fee in cents charged to a member for a book when the book is finally brought back to the front desk. Submitted code, on days_late=2, cents_per_day=499, gave 998. Maintainer: wanted 1000.

**5.** Asked: In the choir planner Cantata, a function building the greeting line at the top of a rehearsal reminder for one singer who is expected at the next weekly rehearsal in the church hall. Submitted code, on first='Noor', last='Haddad', gave 'Dear Haddad'. Maintainer: wanted 'Dear Noor'.

**6.** Asked: In the courier app Parcelhop, a function returning the average delivery time in minutes of the runs made by a given rider for the weekly performance page that dispatchers look at. Submitted code, on runs=[{'rider': 'ana', 'minutes': 30}], rider='bo', gave 0. Maintainer: wanted -1.

**7.** Asked: In the hiring board Shortlist, a function returning the name of the applicant with the highest interview score so the panel can see at once who to call back first. Submitted code, on [{'name': 'kim', 'score': 8}, {'name': 'raj', 'score': 8}, {'name': 'lee', 'score': 6}], gave 'kim'. Maintainer: wanted 'raj'.

**8.** Asked: In the billing tool Tallyrook, a function returning the total hours booked on a project from its timesheet entries for the summary line at the top of the draft invoice. Submitted code, on entries=[{'hours': 3}, {'hours': None}, {'hours': 5}], gave 8. Maintainer: wanted None.

**9.** Asked: In the CRM Handshake, a function taking synced contact records and returning one record for each contact id. Submitted code, on [{'id': 1, 'city': 'Lyon'}, {'id': 2, 'city': 'Oslo'}, {'id': 1, 'city': 'Nice'}], gave [{'id': 1, 'city': 'Lyon'}, {'id': 2, 'city': 'Oslo'}]. Maintainer: wanted [{'id': 2, 'city': 'Oslo'}, {'id': 1, 'city': 'Nice'}].

**10.** Asked: In the bar stock app Cellarman, a function returning the bottle counts for each rack, in rack order, after an inventory walk. Submitted code, on [{'rack': 1, 'bottles': -2}, {'rack': 2, 'bottles': 7}], gave [-2, 7]. Maintainer: wanted [0, 7].

**11.** Asked: In the club app Courtside, a function counting matches won per player, from scoresheets where members write their own names. Submitted code, on [{'winner': 'Deshawn'}, {'winner': 'DESHAWN'}, {'winner': 'Ines'}], gave {'Deshawn': 1, 'DESHAWN': 1, 'Ines': 1}. Maintainer: wanted {'deshawn': 2, 'ines': 1}.

**12.** Asked: In the clinic diary Slotbook, a function returning patient initials ordered by appointment time, earliest first for the screen that hangs in the clinic waiting room. Submitted code, on [{'who': 'RT', 'time': '10:00'}, {'who': 'AB', 'time': '09:00'}, {'who': 'MK', 'time': '10:00'}], gave ['AB', 'RT', 'MK']. Maintainer: accepted.

**13.** Asked: In the allotment planner Plotshare, a function grouping plot numbers by the holder's name as entered on the paper form. Submitted code, on [{'holder': 'Okafor', 'plot': 3}, {'holder': 'okafor', 'plot': 8}], gave {'Okafor': [3], 'okafor': [8]}. Maintainer: wanted {'okafor': [3, 8]}.

**14.** Asked: In the order screen Fryline, a function returning each order's current status from a list of kitchen events, one per order. Submitted code, on [{'id': 7, 'status': 'new'}, {'id': 8, 'status': 'new'}, {'id': 7, 'status': 'done'}], gave [{'id': 7, 'status': 'done'}, {'id': 8, 'status': 'new'}]. Maintainer: wanted [{'id': 8, 'status': 'new'}, {'id': 7, 'status': 'done'}].

**15.** Asked: In the gym app Ironclad, a function returning the set numbers of a workout, counting from one up to the planned number so the app can draw one tick box for each of them. Submitted code, on planned_sets=4, gave [1, 2, 3]. Maintainer: wanted [1, 2, 3, 4].

**16.** Asked: In the warehouse tool Shelfsense, a function returning a mapping from each part to the quantity of it on the shelf. Submitted code, on [{'part': 'bolt', 'qty': 40}, {'part': 'washer', 'qty': -3}], gave {'bolt': 40, 'washer': -3}. Maintainer: wanted {'bolt': 40, 'washer': 0}.

**17.** Asked: In the weather diary Raindrop, a function returning the total millimetres of rain recorded at one station for the monthly summary page that volunteers print and share. Submitted code, on records=[{'station': 'north', 'mm': 4}, {'station': 'north', 'mm': 9}], station='south', gave 0. Maintainer: accepted.

**18.** Asked: In the reading tracker Dogear, a function returning the titles of the books that the reader has already finished for the shelf view that shows what can be passed on to friends. Submitted code, on [{'title': 'Emma', 'finished': True}, {'title': 'Ulysses', 'finished': False}], gave ['Ulysses']. Maintainer: wanted ['Emma'].

**19.** Asked: In the greenhouse monitor Leafwatch, a function returning the highest temperature logged in a chosen bay for the small display panel mounted beside the greenhouse door. Submitted code, on logs=[{'bay': 2, 'temp': 21}, {'bay': 2, 'temp': 24}], bay=5, gave None. Maintainer: wanted -1.

**20.** Asked: In the auction tool Gavelbox, a function returning the spread between the largest and smallest bid on a lot for the panel the auctioneer reads before closing the sale. Submitted code, on bids=[{'lot': 'L1', 'amount': 500}, {'lot': 'L1', 'amount': 650}], lot='L9', gave 0. Maintainer: wanted -1.

**21.** Asked: In the noise monitor Hushline, a function returning how many readings were louder than a given limit in decibels for the evening report that goes to the building manager. Submitted code, on readings=[{'db': 71}, {'db': None}, {'db': 90}, {'db': 55}], limit=60, gave 2. Maintainer: accepted.

**22.** Asked: In the ticket desk Curtaincall, a function returning the cents to refund a buyer for the seats they cancelled when a performance they booked is moved to another night of the same run. Submitted code, on seat_cents=[1232, 401], gave 1633. Maintainer: accepted.

**23.** Asked: In the furniture catalogue Oakline, a function returning the names of items priced between a lower and an upper figure. Submitted code, on items=[{'n': 'stool', 'p': 20}, {'n': 'desk', 'p': 75}, {'n': 'sofa', 'p': 90}], low=20, high=90, gave ['stool', 'desk', 'sofa']. Maintainer: wanted ['desk'].

**24.** Asked: In the school portal Rollcall, a function returning a pupil's attendance as a percentage of the lessons held for the report card that is sent home at the end of term. Submitted code, on attended=7, held=8, gave 87.5. Maintainer: wanted 87.

**25.** Asked: In the news reader Broadsheet, a function cutting a list of headlines into pages holding a set number each. Submitted code, on headlines=['a', 'b', 'c', 'd', 'e'], per_page=2, gave [['a', 'b'], ['c', 'd'], ['e']]. Maintainer: wanted [['a'], ['b', 'c'], ['d', 'e']].

**26.** Asked: In the shop till Penny, a function returning the discount percent for a voucher code scanned from a printed slip at the counter just before the sale is rung up. Submitted code, on vouchers=[{'code': 'aB7x', 'off': 10}, {'code': 'AB7X', 'off': 25}], code='AB7X', gave 25. Maintainer: accepted.

**27.** Asked: In the chore app Tidyup, a function returning the percentage of a household's chores that have been completed for the progress ring on the shared tablet in the family kitchen. Submitted code, on done=2, total=3, gave 66.7. Maintainer: wanted 66.

**28.** Asked: In the cooking site Potluck, a function returning recipe titles ordered from best rated to worst rated. Submitted code, on [{'title': 'soup', 'stars': 5}, {'title': 'flan', 'stars': 5}, {'title': 'loaf', 'stars': 3}], gave ['soup', 'flan', 'loaf']. Maintainer: wanted ['flan', 'soup', 'loaf'].

**29.** Asked: In the trail guide Waymark, a function returning walk names in alphabetical order for the index at the back of the printed guidebook that is sold at the visitor centre. Submitted code, on ['Ridge', 'Abbey', 'Mill'], gave ['Ridge', 'Mill', 'Abbey']. Maintainer: wanted ['Abbey', 'Mill', 'Ridge'].

**30.** Asked: In the venue planner Hallpass, a function returning how many chairs there are altogether across the rooms of a building. Submitted code, on [{'room': 'A', 'chairs': 30}, {'room': 'B', 'chairs': -4}, {'room': 'C', 'chairs': 12}], gave 38. Maintainer: wanted 42.

**31.** Asked: In the backup tool Vaultling, a function returning what percentage of the disk quota a user has used up for the warning bar that appears on the settings screen. Submitted code, on used_gb=1, quota_gb=3, gave 33.33. Maintainer: wanted 33.

**32.** Asked: In the cycling app Spokelog, a function returning the total kilometres of a tour from its list of stages for the headline figure on the page that riders share. Submitted code, on stages=[{'name': 'coast', 'km': None}, {'name': 'hills', 'km': 62}], gave 62. Maintainer: wanted None.

**33.** Asked: In the home automation hub Lampwork, a function returning the device ids, without repeats, from a stream of status messages. Submitted code, on [{'id': 'd4', 'on': True}, {'id': 'd9', 'on': True}, {'id': 'd4', 'on': False}], gave ['d4', 'd9']. Maintainer: wanted ['d9', 'd4'].

**34.** Asked: In the shop dashboard Stallkeeper, a function returning product names ranked from most to fewest units sold. Submitted code, on [{'product': 'mug', 'sold': 4}, {'product': 'cap', 'sold': 9}, {'product': 'pin', 'sold': 4}], gave ['cap', 'mug', 'pin']. Maintainer: wanted ['cap', 'pin', 'mug'].

**35.** Asked: In the mailing tool Postmark, a function breaking a recipient list into send batches of at most a given size. Submitted code, on recipients=['u1', 'u2', 'u3', 'u4', 'u5'], size=3, gave [['u1', 'u2', 'u3'], ['u4', 'u5']]. Maintainer: wanted [['u1', 'u2'], ['u3', 'u4', 'u5']].

**36.** Asked: In the parcel locker service Boxby, a function converting a parcel weight in grams to kilograms for printing on the label that the courier sticks on the door of the locker. Submitted code, on grams=2500, gave 25.0. Maintainer: wanted 2.5.

**37.** Asked: In the rota tool Clockface, a function returning the staff whose shift starts between two hours of the day so the manager can plan who covers the front counter. Submitted code, on shifts=[{'who': 'jo', 'start': 9}, {'who': 'sam', 'start': 13}], first=9, last=17, gave ['jo', 'sam']. Maintainer: wanted ['sam'].

**38.** Asked: In the print shop Inkwell, a function returning the cents a customer is charged for an order of photocopies when they collect the finished job from the shop counter. Submitted code, on pages=57, cents_per_page=7, setup_cents=2, gave 401. Maintainer: wanted 405.

**39.** Asked: In the farm shop system Cratefull, a function packing a line of egg cartons into crates of a fixed capacity. Submitted code, on cartons=[1, 2, 3, 4, 5, 6, 7], capacity=3, gave [[1, 2, 3], [4, 5, 6], [7]]. Maintainer: wanted [[1], [2, 3, 4], [5, 6, 7]].

**40.** Asked: In the fleet tracker Haulpost, a function returning the total litres of fuel bought by one truck over a month for the running cost sheet that the depot keeps. Submitted code, on fills=[{'litres': 120}, {'litres': 80}, {'litres': None}], gave 200. Maintainer: wanted None.

**41.** Asked: In the car park system Bayminder, a function returning the fee in cents that a driver is charged for a stay when they pay at the machine beside the exit barrier. Submitted code, on minutes=112, cents_per_minute=11, gave 1232. Maintainer: wanted 1235.

**42.** Asked: In the aquarium logger Finwatch, a function returning the water readings that fall between a minimum and a maximum temperature for the chart that the keeper checks each morning. Submitted code, on readings=[23, 24, 25, 26, 27], minimum=24, maximum=26, gave [24, 25, 26]. Maintainer: wanted [25].
