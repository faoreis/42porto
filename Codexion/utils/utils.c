bool ft_is_valid_number(const char *str)
{
    if (str == NULL || *str == '\0')
        return false;

    while (*str)
    {
        if (*str < '0' || *str > '9')
            return false;
        str++;
    }
    return true;
}