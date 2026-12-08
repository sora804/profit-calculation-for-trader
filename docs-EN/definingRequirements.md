Cross-border e-commerce profit calculation API
This file holds the requirements and specification (it does not cover implementation such as architecture, functions, classes, or variables).
For implementation details, see `designDocument.md`.

# Purpose
Importers and exporters can calculate their profit.

# Completion criteria = features to build
Profit can be calculated.
- Enter purchase information on the website.
- Enter where the purchased product will be sold.
- The profit is then shown together with "sales (yen)" − "purchase cost (yen)" − "expenses (yen)".

Convert foreign currencies to Japanese yen.

Record to a spreadsheet of the registered email address, as CSV.

Login feature (user name and password).

# Approach
## backend (by feature)
### Profit calculation
Profit is calculated with "profit = sales − purchase cost − expenses".

"Expenses" are shipping fees, customs duties, platform fees, payment fees, and currency exchange fees.
These are handled in the class design.


### Currency conversion
The currencies are determined from the entered "purchase country" and "sales country".
An exchange rate API converts the "foreign currency" to "yen". The numeric yen value is returned, and that data goes to the frontend.

If the currency is already Japanese yen, nothing is done.
The exchange rate API converts the currencies of the purchase country and the sales country to Japanese yen.

*** What about a transaction in US dollars in China???

### Record to a spreadsheet of the registered email address, as CSV
Runs in the cloud.
Should it be automatic? It seems better to let the user choose.

Steps???
- Connect the account
- Create a new spreadsheet
- Record




### Login feature
Implement login with "user name and password".
The user name is the email address. The password is stored hashed. The email is stored as plain text so that reset emails can be sent (see section 7 of `designDocument.md`).
Condition: only Gmail addresses are accepted. Others are rejected at registration.

Method: sessions (cookie).
[WHY] The framework provides it, so development is fast.
** No plans for social login, passkeys, and the like.

todo: study how it works
      including the security aspects

What if the user forgets the user name or password?
Reset through a verification email. Phone is not supported.

## frontend
### Registration screen (input)
"Product name, purchase unit price, purchase quantity, purchase country, currency, platform used, payment method at purchase, shipping fee at purchase"
"Sale unit price, sale quantity, sales country, currency, platform used, customer's payment method, shipping fee at sale"
The user enters the two groups above. They are two separate blocks on one screen.


Entering a country name fills in that country's currency automatically. The user can change it.
Supported countries: United States, Japan, United Kingdom, Australia, China, Taiwan, Thailand, Vietnam, Indonesia, Malaysia, Singapore, Philippines, Germany, France, Italy, Spain

A "Calculate profit" button is at the bottom.

### Result screen
"Profit" is shown prominently at the top.
"Sales (yen)" − "purchase cost (yen)" − "expenses (yen)" are shown below the profit, with the values in yen.
Below the sales amount, the sales country name and
(the original sentence is unfinished)

A "Back" button is at the bottom left.


Provide default values, the ones obtained by asking an AI.
Also build in AI? Can the client's AI be used? I do not want to use the Claude API, because of cost.



Required data:
Purchase id (system side), amount and currency, product name, link (may be empty)
