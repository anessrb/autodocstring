def calculate_total(items, tax_rate=0.2):
    """Calculate the total cost of a list of items, including tax.

Args:
    items (list[dict]): A list of dictionaries containing 'price' and 'quantity' keys.
    tax_rate (float, optional): The tax rate as a decimal. Defaults to 0.2.

Returns:
    float: The total cost, including tax."""
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    tax = subtotal * tax_rate
    return subtotal + tax


def find_user_by_id(users, user_id):
    """Retrieves a user by their unique identifier from a list of users.

Args:
    users (list[dict]): A list of user dictionaries, each containing an 'id' key.
    user_id (int): The ID of the user to be retrieved.

Returns:
    dict: The user dictionary matching the provided ID, or None if not found."""
    for user in users:
        if user['id'] == user_id:
            return user
    return None


class DataProcessor:
    """Processes raw data from a specified data source, applies transformations, and returns the processed data.

Args:
    data_source (object): The source of the raw data.

Returns:
    list: A list of dictionaries containing the processed data."""
    def __init__(self, data_source):
        """Initializes the object with a data source and an empty list to store processed data.

Args:
    data_source (any): The source of the data to be processed.

Returns:
    None: The object is initialized, no value is returned."""
        self.data_source = data_source
        self.processed_data = []

    def process(self):
        """Fetches and processes raw data, applying transformations to each item.

Args:
    None: This method does not take any parameters.

Returns:
    list: A list of processed data items."""
        raw_data = self._fetch_data()
        self.processed_data = [self._transform(item) for item in raw_data]
        return self.processed_data

    def _fetch_data(self):
        """Fetches data from the configured data source.

Args:
    None: This method does not take any parameters.

Returns:
    object: The fetched data from the data source."""
        return self.data_source.get_data()

    def _transform(self, item):
        """Transforms an item into a standardized dictionary format.

Args:
    item (dict): The item to be transformed, expected to contain 'id' and optionally 'value'.

Returns:
    dict: A dictionary with 'id', 'value', and 'processed' keys, where 'value' is doubled if present in the input item."""
        return {
            'id': item.get('id'),
            'value': item.get('value', 0) * 2,
            'processed': True
        }