{% macro to_utc(column_name) %}
    {# Convert a timestamp with time zone to a plain UTC timestamp. See F4: the BST bug. #}
    timezone('UTC', {{ column_name }})
{% endmacro %}